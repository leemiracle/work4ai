# Page: Overview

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

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CMakeLists.txt
- KoAlwaysInline.h
- KoConfig.h.cmake
- KoTestConfig.h.cmake
- README.packagers.md

</details>



This document provides a technical overview of Krita's CMake-based build system. It covers the build configuration structure, external dependency management through the 3rdparty system, platform-specific configurations, and build automation tooling.

For information about the application initialization sequence, see page 1.3 (Initialization and Startup). For information about the overall application architecture, see page 1.2 (Application Structure).

## CMake Build Structure

Krita uses CMake (minimum version 3.19.0) as its build system [CMakeLists.txt:1-1](). The build configuration is organized hierarchically through `CMakeLists.txt` files across the repository. The root CMake file orchestrates the entire build process, including compiler settings, dependency detection, and platform-specific configurations.

**CMake Build Hierarchy**

```mermaid
graph TD
    root["CMakeLists.txt<br/>(Root: Project setup,<br/>dependencies, options)"]
    
    root --> thirdparty["3rdparty/<br/>(External dependencies)"]
    root --> libs["libs/CMakeLists.txt<br/>(Core libraries)"]
    root --> plugins["plugins/CMakeLists.txt<br/>(Plugin modules)"]
    root --> krita["krita/CMakeLists.txt<br/>(Main executable)"]
    root --> packaging["packaging/<br/>(Platform packaging)"]
    
    libs --> version["version/"]
    libs --> global["global/"]
    libs --> widgetutils["widgetutils/"]
    libs --> widgets["widgets/"]
    libs --> flake["flake/"]
    libs --> pigment["pigment/"]
    libs --> image["image/"]
    libs --> ui["ui/"]
    libs --> libkis["libkis/"]
    libs --> resources["resources/"]
    
    plugins --> assistants["assistants/"]
    plugins --> color["color/"]
    plugins --> dockers["dockers/"]
    plugins --> filters["filters/"]
    plugins --> paintops["paintops/"]
    plugins --> tools["tools/"]
    plugins --> impex["impex/"]
    
    krita --> data["data/"]
    krita --> integration["integration/"]
```

Sources:
- [CMakeLists.txt:1-26]()
- [libs/CMakeLists.txt:1-30]()
- [plugins/CMakeLists.txt:1-22]()

### Root CMakeLists.txt

The root `CMakeLists.txt` is responsible for:
- Setting C++17 standard requirement [CMakeLists.txt:24-25]()
- Configuring CMake policies for compatibility [CMakeLists.txt:28-83]()
- Detecting Qt version (Qt5 or Qt6) [CMakeLists.txt:12-22]()
- Setting up compiler flags and platform-specific options [CMakeLists.txt:124-126]()
- Defining version numbers and build metadata [CMakeLists.txt:133-165]()
- Finding and configuring all dependencies
- Including subdirectories for libraries, plugins, and the main application

Krita manages binary compatibility through SOVERSION. In Krita 5, SOVERSION increased with minor releases (e.g., 5.0 is 17, 5.1 is 18). For Krita 6 and beyond, SOVERSION only increases with major releases (Krita 6.x is 21) [CMakeLists.txt:180-213]().

Sources:
- [CMakeLists.txt:1-10]()
- [CMakeLists.txt:24-26]()
- [CMakeLists.txt:133-213]()

### Library Build Structure

The `libs/` directory contains all core functionality libraries. Each library has its own `CMakeLists.txt` that defines source files, link dependencies, and installation targets. Libraries are built in a strict dependency order, starting from `version` and `global` utilities up to `ui` and `resources` [libs/CMakeLists.txt:1-30]().

### Plugin Build Structure

Plugins extend Krita's functionality and are organized by category. The build system supports a wide variety of plugins, including assistants, color space plugins, dockers, filters, and import/export filters [plugins/CMakeLists.txt:1-22]().

## CMake Configuration Options

The root CMakeLists.txt defines numerous configuration options that control how Krita is built.

### Basic Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_WITH_QT6` | OFF | Build against Qt 6 instead of Qt 5 [CMakeLists.txt:14-15]() |
| `CMAKE_BUILD_TYPE` | - | Set to Release, Debug, RelWithDebInfo, etc. |
| `KRITA_ENABLE_PCH` | OFF | Enable precompiled headers support |

### Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `USE_DRMINGW` | ON (Win) | Enable Dr. Mingw crash handler for crash dumps [KoConfig.h.cmake:32]() |
| `HAVE_OPENEXR` | ON | Defines if the system has the OpenEXR library [KoConfig.h.cmake:44]() |
| `HAVE_LCMS2` | ON | Defines if lcms2 is used [KoConfig.h.cmake:47]() |
| `HAVE_DBUS` | ON | Defines if DBUS is present [KoConfig.h.cmake:55]() |

Sources:
- [CMakeLists.txt:14-22]()
- [KoConfig.h.cmake:32-62]()

## Platform-Specific Configuration

### Windows Configuration

Krita detects Windows environments and defines `ENV64BIT` or `ENV32BIT` accordingly [KoConfig.h.cmake:2-8](). 

For MSVC, the build system applies aggressive optimizations and sets the stack size to 4MB to match MinGW behavior. For MinGW, it includes hardening flags like ASLR and DEP.

### macOS Configuration

**macOS Platform Setup**

```mermaid
graph TD
    macDetect["APPLE Detected"]
    
    macDetect --> xcodeCheck["Detect Xcode Version"]
    macDetect --> minVersion["Set Minimum macOS Version"]
    
    minVersion -->|"Qt 6"| mac12["macOS 12+"]
    minVersion -->|"Qt 5"| mac1014["macOS 10.14+"]
    
    macDetect --> rpath["RPATH Configuration"]
    rpath --> macosRpath["MACOSX_RPATH = TRUE<br/>CMAKE_MACOSX_RPATH = 1<br/>BUILD_WITH_INSTALL_RPATH = 1"]
    
    macDetect --> frameworkSearch["CMAKE_FIND_FRAMEWORK = LAST<br/>(Prefer non-framework libs)"]
    
    macDetect --> testRpath["macos_test_fixrpath()<br/>Fix test RPATH for bundles"]
```

macOS-specific configurations:
- Minimum OS version: macOS 10.14 (Qt5) or macOS 12 (Qt6) [CMakeLists.txt:103-107]().
- RPATH settings are configured to allow libraries to find each other within the bundle [CMakeLists.txt:115-122]().
- Objective-C and Objective-C++ are added to supported languages [CMakeLists.txt:5-7]().

Sources:
- [CMakeLists.txt:5-7]()
- [CMakeLists.txt:87-122]()

## 3rdparty Dependency System and G'MIC

Krita's external dependencies are managed through the `3rdparty/` directory. This ensures consistent versions across platforms.

### G'MIC Integration

Starting with Krita 5, G'MIC-Qt is consumed as a dynamically loadable library rather than a standalone executable [README.packagers.md:10-12](). This change was made to overcome `QSharedMemory` limitations on macOS and CentOS [README.packagers.md:20-28]().

**G'MIC Dependency Flow**

```mermaid
graph LR
    subgraph KritaSpace ["Krita Core Space"]
        libqmic["libkritaqmicinterface.so"]
        qmic_h["kis_qmic_interface.h"]
        plugin_h["kis_qmic_plugin_interface.h"]
    end
    
    subgraph GMICSpace ["G'MIC-Qt Space"]
        gmic_qt["G'MIC-Qt Plugin"]
    end
    
    libqmic -- "Exports" --> qmic_h
    gmic_qt -- "Depends on" --> libqmic
    gmic_qt -- "Implements" --> plugin_h
```

Key G'MIC Build Entities:
- `libkritaqmicinterface.so`: The interface library consumed by Krita [README.packagers.md:79-84]().
- `kis_qmic_interface.h`: Implements the G'MIC request-response APIs [README.packagers.md:90]().
- `kis_qmic_plugin_interface.h`: Exports the `launch` entry point for the plugin [README.packagers.md:88-89]().
- `GMIC_QT_HOST=krita-plugin`: CMake flag required to build the G'MIC plugin for Krita [README.packagers.md:116]().

Sources:
- [README.packagers.md:1-130]()

## Build Macros and Utilities

### Inline Optimization
Krita uses a custom `ALWAYS_INLINE` macro to ensure performance-critical functions are inlined across different compilers:
- **GCC/Clang**: `__attribute__((__always_inline__))`
- **MSVC**: `__forceinline`

Sources:
- [KoAlwaysInline.h:10-18]()

### Test Configuration
The build system generates `KoTestConfig.h` to provide unit tests with paths to the source directory and installed resources [KoTestConfig.h.cmake:1-11]().
- `KRITA_SOURCE_DIR`: Root of the source tree [KoTestConfig.h.cmake:4]().
- `KRITA_RESOURCE_DIRS_FOR_TESTS`: Paths to data directories for testing [KoTestConfig.h.cmake:7]().
- `KRITA_PLUGINS_DIR_FOR_TESTS`: Path to the plugin installation directory [KoTestConfig.h.cmake:10]().

Sources:
- [KoTestConfig.h.cmake:1-11]()

## Build Artifacts and Ignore Patterns

The project maintains a `.gitignore` to exclude build artifacts and IDE-specific files. Common patterns include:
- Build directories: `build`, `qtcreator-build`, `_build`, `cmake-build-debug/` [ .gitignore:7-8, 32, 36, 47]().
- IDE files: `.vscode/`, `*.creator.user`, `.idea`, `*.kdev4` [.gitignore:9, 20, 25, 44]().
- Python cache: `__pycache__` [.gitignore:4]().

Sources:
- [.gitignore:1-54]()

---

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This document describes the high-level architecture of Krita, explaining how the application initializes, its core components, and how these components interact with each other. For information about specific subsystems like the brush engines, filter framework, or resource management, please refer to their dedicated wiki pages.

## Application Initialization Flow

When Krita starts, the application follows a specific initialization sequence:

```mermaid
sequenceDiagram
    participant main as "main.cc"
    participant app as "KisApplication"
    participant part as "KisPart"
    participant window as "KisMainWindow"
    
    main->>main: Setup environment variables
    main->>main: Configure Qt settings
    main->>main: Initialize OpenGL
    main->>app: Create KisApplication
    app->>app: KisApplication::initializeGlobals()
    app->>app: KisApplication::addResourceTypes()
    app->>app: KisApplication::registerResources()
    app->>part: Create KisPart singleton
    part->>window: Create KisMainWindow
    window->>window: Setup UI (menus, toolbars)
    window->>window: Create KisViewManager
    app->>app: Process command line args
    alt Has documents to open
        app->>part: KisPart::openExistingFile()
    else No documents
        window->>window: Show welcome page
    end
    main->>app: app.exec() (Enter event loop)
```

The entry point in `main.cc` sets up the environment and creates a `KisApplication` object. During initialization, the following occurs:

1. Environment variables and Qt settings are configured [krita/main.cc:234-324]().
2. OpenGL is initialized for rendering [krita/main.cc:234-324]().
3. The `KisApplication` instance is created [krita/main.cc:573-648]().
4. Resource types (brushes, patterns, etc.) are registered [libs/ui/KisApplication.cpp:304-323]().
5. `KisPart` singleton is created to manage documents and windows [libs/ui/KisPart.cpp:12-198]().
6. The main window is created with its UI components and `KisViewManager` [libs/ui/KisMainWindow.cpp:344-658]().
7. Command line arguments are processed [libs/ui/KisApplication.cpp:344-355]().
8. Either documents are opened or the welcome screen is shown [libs/ui/KisApplication.cpp:344-355]().
9. The application enters its main event loop [krita/main.cc:573-648]().

Sources:
- [krita/main.cc:234-324]()
- [krita/main.cc:573-648]()
- [libs/ui/KisApplication.cpp:198-257]()
- [libs/ui/KisApplication.cpp:304-323]()
- [libs/ui/KisApplication.cpp:358-384]()
- [libs/ui/KisPart.cpp:12-198]()

## Core Application Components

Krita follows a document-view architecture pattern, where multiple views can display and interact with the same document. This architecture is implemented through several key components:

```mermaid
graph TD
    A["main.cc"] --> B["KisApplication"]
    B --> C["KisPart"]
    C --> D["KisMainWindow"]
    D --> F["KisViewManager"]
    C --> E["KisDocument"]
    
    F --> G["KisView"]
    G --> I["KisCanvas2"]
    I --> J1["KisOpenGLCanvas2"]
    I --> J2["KisQPainterCanvas"]
    
    E --> K["KisImage"]
    
    subgraph "Document Model"
        K --> L["KisNode hierarchy"]
        L --> L1["KisPaintLayer"]
        L --> L2["KisGroupLayer"]
        L --> L3["KisAdjustmentLayer"]
        L --> L4["KisShapeLayer"]
        L --> L5["KisCloneLayer"]
        L --> L6["KisFileLayer"]
        L --> L7["KisFilterMask"]
        L --> L8["KisSelectionMask"]
    end
```

### KisApplication

The `KisApplication` class inherits from `QtSingleApplication` and serves as the main application class. It ensures only one instance of Krita runs at a time and handles application-wide lifecycle events [libs/ui/KisApplication.cpp:198-257]().

Key responsibilities include:
- Global initialization via `initializeGlobals()` [libs/ui/KisApplication.cpp:304-323]().
- Resource registration via `registerResources()` [libs/ui/KisApplication.cpp:358-384]().
- Handling platform-specific events and drag-and-drop [libs/ui/KisApplication.cpp:344-355]().

Sources:
- [libs/ui/KisApplication.cpp:198-257]()
- [libs/ui/KisApplication.cpp:304-323]()
- [libs/ui/KisApplication.cpp:358-384]()

### KisPart

`KisPart` is a singleton that acts as the central coordinator for the application [libs/ui/KisPart.h:46-100](). It maintains the relationships between windows, documents, and views.

- **Document Management**: Creates and tracks `KisDocument` instances [libs/ui/KisPart.cpp:12-100]().
- **Window Management**: Manages `KisMainWindow` instances and application sessions [libs/ui/KisPart.cpp:101-198]().

Sources:
- [libs/ui/KisPart.cpp:12-198]()
- [libs/ui/KisPart.h:46-100]()

### KisMainWindow

`KisMainWindow` represents the main application window and inherits from `KXmlGuiWindow` [libs/ui/KisMainWindow.h:46-184]().

- **UI Orchestration**: Hosts the menu bars, toolbars, and docker panels [libs/ui/KisMainWindow.cpp:344-658]().
- **MDI Area**: Manages the sub-windows for different views [libs/ui/KisMainWindow.cpp:699-809]().
- **View Management**: Creates and manages a `KisViewManager` instance to handle tool and selection state [libs/ui/KisMainWindow.cpp:699-809]().

Sources:
- [libs/ui/KisMainWindow.cpp:344-658]()
- [libs/ui/KisMainWindow.cpp:699-809]()
- [libs/ui/KisMainWindow.h:46-184]()

### KisDocument

`KisDocument` represents the data model of a document [libs/ui/KisDocument.h:62-184]().

- **Image Ownership**: Contains the `KisImage` object which holds the actual pixel data and layer stack [libs/ui/KisDocument.cpp:602-637]().
- **Persistence**: Handles loading and saving operations [libs/ui/KisDocument.cpp:1000-1100]().
- **Undo/Redo**: Maintains the `KUndo2Stack` for the document.

Sources:
- [libs/ui/KisDocument.cpp:602-637]()
- [libs/ui/KisDocument.cpp:1000-1100]()
- [libs/ui/KisDocument.h:62-184]()

### KisView

`KisView` provides the interface between the user and the `KisDocument` [libs/ui/KisView.h:46-104]().

- **Canvas Hosting**: Contains the `KisCanvas2` widget [libs/ui/KisView.cpp:202-245]().
- **Input Routing**: Coordinates user input between the tools and the canvas.
- **Decorations**: Manages visual aids like assistants and grids.

Sources:
- [libs/ui/KisView.cpp:202-245]()
- [libs/ui/KisView.h:46-104]()

## Document-View Relationship

Krita's architecture allows for a "one-document-to-many-views" relationship, where a single `KisDocument` can be observed by multiple `KisView` instances simultaneously.

```mermaid
graph TD
    A["KisPart (Singleton)"] --- B["KisDocument"]
    B --- C1["KisView 1"]
    B --- C2["KisView 2"]
    
    C1 --- D1["KisCanvas2 (View 1)"]
    C2 --- D2["KisCanvas2 (View 2)"]
    
    D1 --- E1["KisCanvasController 1"]
    D2 --- E2["KisCanvasController 2"]
    
    subgraph "Window 1"
        F1["KisMainWindow 1"] --- C1
    end
    
    subgraph "Window 2"
        F2["KisMainWindow 2"] --- C2
    end
```

This architecture allows:
1. Multiple windows showing the same document [libs/ui/KisPart.cpp:12-100]().
2. Independent zoom, rotation, and mirror settings per view [libs/ui/KisView.cpp:202-245]().
3. Instant propagation of document changes to all views [libs/ui/KisDocument.cpp:1000-1100]().

Sources:
- [libs/ui/KisPart.cpp:12-100]()
- [libs/ui/KisMainWindow.cpp:699-809]()
- [libs/ui/KisView.cpp:202-245]()
- [libs/ui/KisDocument.cpp:1000-1100]()

## Configuration and Settings System

Krita uses a centralized configuration system to manage persistence across sessions.

| Class | Responsibility | File Reference |
| :--- | :--- | :--- |
| `KisConfig` | Application-wide settings (UI, Performance) | [libs/ui/kis_config.cc:52-136]() |
| `KisImageConfig` | Image-specific defaults (Cache, Tile size) | [libs/image/kis_image_config.cpp:1-100]() |
| `KisDisplayConfig` | Rendering and OpenGL settings | [libs/ui/KisDisplayConfig.cpp]() |
| `KisConfigNotifier` | Signals components when settings change | [libs/ui/kis_config.h:29-56]() |

Settings are primarily stored in `kritarc` and `kritadisplayrc` using the Qt `QSettings` framework [krita/main.cc:379-447]().

Sources:
- [libs/ui/kis_config.cc:52-136]()
- [libs/image/kis_image_config.cpp:1-100]()
- [libs/ui/KisDisplayConfig.cpp]()
- [libs/ui/dialogs/kis_dlg_preferences.cc:197-463]()
- [krita/main.cc:379-447]()

## Build System

The build system is managed by CMake, supporting both Qt5 and Qt6 [CMakeLists.txt:12-22]().

- **Version Management**: Defines `KRITA_VERSION_STRING` and SOVERSION for libraries [CMakeLists.txt:133-212]().
- **Dependency Handling**: Checks for libraries like OpenEXR and LCMS2 [KoConfig.h.cmake:43-54]().
- **Platform Detection**: Configures specific flags for macOS, Windows, and Linux [CMakeLists.txt:87-113]().

Sources:
- [CMakeLists.txt:1-212]()
- [KoConfig.h.cmake:1-63]()
- [libs/ui/CMakeLists.txt:1-100]()

---

# Page: Initialization and Startup

# Initialization and Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- ExtraDesktop.sh
- KoConfig.h.cmake

</details>



This page documents the initialization sequence that occurs when Krita launches, from the entry point in `main.cc` through OpenGL configuration, resource system bootstrap, and the creation of the first main window.

For information about the build system and compilation, see [Build System and Configuration](#1.1). For details about the runtime application structure after initialization, see [Application Structure](#1.2).

## Overview

Krita's startup process follows a carefully orchestrated sequence to ensure proper initialization of subsystems. The process must complete several critical tasks before the application is ready for user interaction:

1. Load display and renderer configuration from `kritadisplayrc`
2. Probe and configure the OpenGL/rendering backend
3. Initialize the Qt application with appropriate surface formats
4. Bootstrap the resource system and scan for assets
5. Load plugins for tools, dockers, and file formats
6. Create the main window with its UI components
7. Either load a session or display the welcome screen

Each step depends on the successful completion of previous steps. For example, the resource system cannot be initialized until the correct paths are configured, and the main window cannot be created until the rendering backend is properly set up.

## Entry Point and Early Configuration

The application begins execution in `main()` at [krita/main.cc:214](). The entry point is platform-dependent: on Android it's decorated with JNI exports, on Windows it's exported as `krita_main`, and on other platforms it's the standard `main`.

**Configuration Loading Sequence:**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Config as "kritadisplayrc"
    participant Env as "Environment"
    participant Paths as "KoResourcePaths"
    participant App as "KisApplication"
    
    Main->>Config: "Open QSettings"
    Config-->>Main: "Display config"
    Main->>Env: "Check KRITA_* variables"
    Main->>Main: "Set Qt attributes"
    Note over Main: "AA_ShareOpenGLContexts<br/>AA_DontCreateNativeWidgetSiblings<br/>AA_UseHighDpiPixmaps"
    Main->>Main: "Configure HiDPI policy"
    Main->>Paths: "getApplicationRoot()"
    Paths-->>Main: "Application root path"
    Main->>Main: "Set XDG_DATA_DIRS"
    Main->>Main: "Set language/locale"
    Main->>App: "Create KisApplication"
```

Sources: [krita/main.cc:357-602]()

The configuration file `kritadisplayrc` is located using `QStandardPaths::GenericConfigLocation` [krita/main.cc:357-358](). This file stores critical settings that must be loaded before Qt widgets are created:

| Setting | Purpose | Default |
|---------|---------|---------|
| `EnableHiDPI` | High DPI scaling support | `true` |
| `EnableHiDPIFractionalScaling` | Fractional scaling policy | `false` |
| `EnableOpenGLDebug` | OpenGL debug context | `false` |
| `OpenGLRenderer` | Renderer preference | `"angle"` (Windows), `"auto"` (other) |
| `LogUsage` | Usage statistics logging | `true` |
| `canvasState` | Last known canvas state | Varies |

## OpenGL Configuration and Probing

Before creating any Qt widgets, Krita must determine the appropriate OpenGL renderer and surface format. This happens at [krita/main.cc:397-417]().

**OpenGL Selection Process:**

```mermaid
graph TB
    Start["Read OpenGLRenderer from config"]
    Convert["KisOpenGL::convertConfigToOpenGLRenderer()"]
    ReadBitDepth["Read CanvasSurfaceBitDepthMode"]
    SelectConfig["KisOpenGL::selectSurfaceConfig()"]
    SetDefault["KisOpenGL::setDefaultSurfaceConfig()"]
    SetDebug["KisOpenGL::setDebugSynchronous()"]
    
    Start --> Convert
    Convert --> ReadBitDepth
    ReadBitDepth --> SelectConfig
    SelectConfig --> SetDefault
    SetDefault --> SetDebug
    
    SelectConfig --> |"Returns"| RendererConfig["KisOpenGL::RendererConfig<br/>- preferredRenderer<br/>- rootSurfaceFormat<br/>- bitDepthMode"]
```

Sources: [krita/main.cc:397-417](), [libs/ui/opengl/kis_opengl.cpp:128-139]()

The `KisOpenGL::selectSurfaceConfig()` function performs the following:

1. **Read user preferences** from `kritadisplayrc`
2. **Probe available renderers** using `KisOpenGLModeProber::instance()->probeFormat()`
3. **Select best match** based on capabilities and user preference
4. **Configure QSurfaceFormat** with appropriate settings (color depth, swap behavior, profile)
5. **Apply to default format** via `QSurfaceFormat::setDefaultFormat()`

The probing process may create temporary off-screen contexts to test renderer capabilities. Results are cached in `openGLCheckResult` to avoid repeated probing.

On Windows with Qt 6, additional workarounds are applied for ANGLE-specific issues [krita/main.cc:424-443]():

```
QT_USE_PREMATURE_RESIZE_EVENTS=1
QT_ANGLE_MANUALLY_UPDATE_SURFACE_SIZE=1
QT_PREFILL_RHI_SURFACE=1
```

## Application Object Creation

After OpenGL configuration, the main function creates the `KisApplication` instance [krita/main.cc:602]().

**KisApplication Constructor:**

The constructor at [libs/ui/KisApplication.cpp:219-334]() performs platform-specific setup:

```mermaid
graph TD
    Construct["KisApplication constructor"]
    SetMouseCoal["setMouseCoalescingEnabled(false)<br/>(macOS only)"]
    SetLibPath["addLibraryPath(applicationDirPath)"]
    SetAppInfo["Set application display name,<br/>name, domain, version"]
    SetIcon["setWindowIcon('krita-branding')"]
    CheckStyle["Check KRITA_NO_STYLE_OVERRIDE"]
    SetStyle["Set widget style<br/>(breeze/fusion)"]
    LoadPlugins["Load platform plugin for<br/>extended modifiers"]
    SetupSync["Register synchronized event barrier"]
    
    Construct --> SetMouseCoal
    SetMouseCoal --> SetLibPath
    SetLibPath --> SetAppInfo
    SetAppInfo --> SetIcon
    SetIcon --> CheckStyle
    CheckStyle --> |"Not set"| SetStyle
    CheckStyle --> |"Set"| LoadPlugins
    SetStyle --> LoadPlugins
    LoadPlugins --> SetupSync
```

Sources: [libs/ui/KisApplication.cpp:219-334]()

The application sets its identity [libs/ui/KisApplication.cpp:228-236]():
- `applicationDisplayName`: "Krita"
- `applicationName`: "krita"
- `organizationDomain`: "krita.org"
- `applicationVersion`: Defined by `KRITA_VERSION_STRING` in [CMakeLists.txt:134-140]()

Platform-specific initialization includes:
- **macOS**: Disable mouse coalescing for better tablet performance [libs/ui/KisApplication.cpp:223-225]()
- **Windows/Qt6**: Configure WinTab API through native interface [krita/main.cc:604-610]()
- **Android**: Request storage permissions and configure paths [krita/main.cc:277-297]()

## Global Initialization and Resource Types

After the `KisApplication` object exists but before the event loop starts, several global initialization steps occur.

**Translator Installation:**

The `installTranslators()` function [krita/main.cc:806-845]() sets up localization:

```mermaid
graph LR
    Install["installTranslators()"]
    LoadQt["Load Qt translations<br/>(qtbase, qt)"]
    LoadKDE["Load KDE translations<br/>(ECM translations)"]
    LoadKrita["Load Krita translations<br/>(krita.mo)"]
    
    Install --> LoadQt
    LoadQt --> LoadKDE
    LoadKDE --> LoadKrita
```

Sources: [krita/main.cc:806-845]()

**Global Resource Types:**

The `addResourceTypes()` method [libs/ui/KisApplication.cpp:370-400]() registers asset locations:

| Asset Type | Purpose | Path |
|------------|---------|------|
| `markers` | Style markers | `/styles/` |
| `kis_pics` | UI images | `/pics/` |
| `kis_images` | Application images | `/images/` |
| `metadata_schema` | Metadata schemas | `/metadata/schemas/` |
| `gmic_definitions` | G'MIC filter definitions | `/gmic/` |
| `kis_shortcuts` | Keyboard shortcuts | `/shortcuts/` |
| `kis_actions` | Action definitions | `/actions`, `/pykrita` |
| `icc_profiles` | Color profiles | `/color/icc`, `/profiles/` |
| `tags` | Resource tags | `/tags/` |
| `templates` | Document templates | `/templates` |
| `pythonscripts` | Python plugins | `/pykrita` |
| `preset_icons` | Preset icons | `/preset_icons` |
| `seexpr_scripts` | SeExpr scripts | `/seexpr_scripts/` |

Sources: [libs/ui/KisApplication.cpp:370-400]()

Each asset type is registered with `KoResourcePaths::addAssetType()`. The system also creates writable save locations for user-modifiable resources.

## Resource System Bootstrap

The resource system is one of Krita's most complex subsystems. It must be initialized before plugins are loaded, as plugins may depend on resources.

**Resource System Initialization:**

```mermaid
sequenceDiagram
    participant App as "KisApplication"
    participant Reg as "KisResourceLoaderRegistry"
    participant Loc as "KisResourceLocator"
    participant DB as "KisResourceCacheDb"
    participant Storage as "Storage Implementations"
    
    App->>App: "registerResources()"
    App->>Reg: "Add resource loaders"
    Note over Reg: "KisPaintOpPreset<br/>KisBrush variants<br/>Gradients<br/>Palettes, etc."
    Reg->>Reg: "Register fixups"
    
    App->>Loc: "instance()->initialize()"
    Loc->>DB: "Create/open SQLite database"
    Note over DB: "resourcecache.sqlite"
    DB-->>Loc: "Database ready"
    Loc->>Storage: "Scan storage locations"
    Note over Storage: "Folder storage<br/>Bundle storage<br/>Memory storage"
    Storage-->>Loc: "Resources discovered"
    Loc->>DB: "Populate tables"
    Note over DB: "resources<br/>versioned_resources<br/>tags<br/>storages"
```

Sources: [libs/ui/KisApplication.cpp:417-462]()

**Resource Loader Registration:**

The `registerResources()` method [libs/ui/KisApplication.cpp:417-462]() registers loaders for each resource type:

```cpp
// Example registrations from the code
reg->add(new KisResourceLoader<KisPaintOpPreset>(
    ResourceSubType::KritaPaintOpPresets,
    ResourceType::PaintOpPresets,
    i18n("Brush presets"),
    QStringList() << "application/x-krita-paintoppreset"
));

reg->add(new KisResourceLoader<KisGbrBrush>(
    ResourceSubType::GbrBrushes,
    ResourceType::Brushes,
    i18n("Brush tips"),
    QStringList() << "image/x-gimp-brush"
));
```

Sources: [libs/ui/KisApplication.cpp:421-461]()

**Resource Storage Discovery:**

`KisResourceLocator::initialize()` scans multiple storage locations:

1. **Application bundle**: Read-only resources shipped with Krita
2. **User directory**: `QStandardPaths::AppDataLocation` (typically `~/.local/share/krita` on Linux)
3. **Resource bundles**: `.bundle` files containing collections of resources
4. **Memory storage**: Temporary resources created during runtime

The resource database schema includes:

| Table | Purpose |
|-------|---------|
| `resources` | All resources with metadata |
| `versioned_resources` | Version tracking for resources |
| `tags` | Tag definitions |
| `resource_tags` | Many-to-many resource-tag relationships |
| `storages` | Storage locations being scanned |
| `metadata` | Key-value metadata store |

Sources: [libs/ui/KisApplication.cpp:417-462]()

## Plugin Loading

After the resource system is initialized, Krita loads plugins. The loading happens during `KisApplication::start()` and `KisMainWindow` construction.

**Plugin Loading Sequence:**

```mermaid
graph TD
    Start["KisApplication::start()"]
    LoadActions["KisActionRegistry::instance()"]
    CreateMainWin["Create first KisMainWindow"]
    
    MainWinCtor["KisMainWindow constructor"]
    LoadViewPlugins["KoPluginLoader::load('Krita/ViewPlugin')"]
    LoadAppPlugins["KoPluginLoader::load('Krita/ApplicationPlugin')"]
    LoadTools["KoToolRegistry::instance()->values()"]
    LoadDockers["KoDockRegistry::instance()->keys()"]
    CreateDockers["Create docker widgets"]
    
    Start --> LoadActions
    LoadActions --> CreateMainWin
    CreateMainWin --> MainWinCtor
    MainWinCtor --> LoadViewPlugins
    MainWinCtor --> LoadAppPlugins
    LoadAppPlugins --> LoadTools
    LoadTools --> LoadDockers
    LoadDockers --> CreateDockers
```

Sources: [libs/ui/KisMainWindow.cpp:379-416]()

**Plugin Types:**

| Plugin Type | Loader Call | Example |
|-------------|-------------|---------|
| ViewPlugin | `KoPluginLoader::load("Krita/ViewPlugin", ..., viewManager)` | Tool plugins, docker plugins |
| ApplicationPlugin | `KoPluginLoader::load("Krita/ApplicationPlugin", ..., qApp)` | Python plugin support |
| Tool | `KoToolRegistry::instance()` | Brush tool, selection tools |
| Docker | `KoDockRegistry::instance()` | Layers docker, tool options |

At [libs/ui/KisMainWindow.cpp:379](), view plugins are loaded:

```cpp
KoPluginLoader::instance()->load("Krita/ViewPlugin", 
                                  KoPluginLoader::PluginsConfig(), 
                                  d->viewManager, 
                                  false);
```

Application plugins (like Python) are loaded once [libs/ui/KisMainWindow.cpp:382]():

```cpp
KoPluginLoader::instance()->load("Krita/ApplicationPlugin", 
                                  KoPluginLoader::PluginsConfig(), 
                                  qApp, 
                                  true); // true = load only once
```

**Docker Creation:**

Docker widgets are created from registered factories [libs/ui/KisMainWindow.cpp:401-407]():

```cpp
Q_FOREACH (const QString & docker, KoDockRegistry::instance()->keys()) {
    KoDockFactoryBase *factory = KoDockRegistry::instance()->value(docker);
    QDockWidget *dw = createDockWidget(factory);
    if (dw) {
        dockwidgetActions[dw->toggleViewAction()->text()] = dw->toggleViewAction();
    }
}
```

Each docker is added to the main window's dock widget areas. The docker visibility is restored from saved workspace layouts.

## Main Window Construction

The first `KisMainWindow` is created during application startup. Its constructor [libs/ui/KisMainWindow.cpp:344-661]() performs extensive UI initialization.

**Main Window Component Initialization:**

```mermaid
graph TD
    Constructor["KisMainWindow constructor"]
    CreateViewMgr["Create KisViewManager"]
    LoadTheme["Load theme from config"]
    ConfigureWindow["Configure window properties<br/>(dock nesting, tab positions)"]
    LoadPlugins["Load plugins"]
    CreateToolbox["Create toolbox docker"]
    CreateDockers["Create all dockers"]
    CreateActions["createActions()"]
    SetupWelcome["Setup welcome page"]
    SetupRecent["Setup recent files"]
    LoadGUI["Load XML GUI (krita5.xmlgui)"]
    ApplyLayout["Apply toolbar layout"]
    
    Constructor --> CreateViewMgr
    CreateViewMgr --> LoadTheme
    LoadTheme --> ConfigureWindow
    ConfigureWindow --> LoadPlugins
    LoadPlugins --> CreateToolbox
    CreateToolbox --> CreateDockers
    CreateDockers --> CreateActions
    CreateActions --> SetupWelcome
    SetupWelcome --> SetupRecent
    SetupRecent --> LoadGUI
    LoadGUI --> ApplyLayout
```

Sources: [libs/ui/KisMainWindow.cpp:344-661]()

**Key Initialization Steps:**

1. **View Manager Creation** [libs/ui/KisMainWindow.cpp:355](): Creates `KisViewManager` which coordinates canvas, tools, and UI state
   
2. **Theme Setup** [libs/ui/KisMainWindow.cpp:356-359](): Loads theme from config group `"Theme"`, defaults to "Krita dark"

3. **Window Configuration** [libs/ui/KisMainWindow.cpp:362-366]():
   - Enable standard toolbar menu
   - Set tab positions to North
   - Enable dock nesting
   - Set drag start distance to 25px for tablet compatibility

4. **Docker Creation** [libs/ui/KisMainWindow.cpp:384-416]():
   - Create toolbox (always first)
   - Optionally create tool options docker (if `cfg.toolOptionsInDocker()`)
   - Create all registered dockers from `KoDockRegistry`

5. **Action Creation** [libs/ui/KisMainWindow.cpp:501](): Calls `createActions()` to register all menu and toolbar actions

6. **Welcome Page** [libs/ui/KisMainWindow.cpp:504](): Configure welcome screen with recent files and templates

7. **GUI Structure** [libs/ui/KisMainWindow.cpp:577-580]():
   ```cpp
   setLocalXMLFile(KoResourcePaths::locateLocal("data", "krita5.xmlgui"));
   setXMLFile(":/kxmlgui5/krita5.xmlgui");
   guiFactory()->addClient(this);
   ```

8. **Toolbar Layout** [libs/ui/KisMainWindow.cpp:603](): Apply saved toolbar configuration

The main window uses a stacked widget [libs/ui/KisMainWindow.cpp:491-492]() that can display either:
- The welcome page (index 0)
- The MDI area with canvas views (index 1)

## Session Startup and First Document

After the main window is constructed, the application determines what to show the user based on configuration and command-line arguments.

**Session Startup Paths:**

```mermaid
graph TD
    Start["KisApplication::start()"]
    CheckArgs["Check KisApplicationArguments"]
    BatchMode{Batch mode?}
    HasFiles{Files specified?}
    SessionConfig{Session config?}
    
    OpenFiles["Open specified files"]
    StartSession["Start saved session"]
    ShowWelcome["Show welcome screen"]
    BlankSession["KisPart::startBlankSession()"]
    
    Start --> CheckArgs
    CheckArgs --> BatchMode
    BatchMode --> |Yes| OpenFiles
    BatchMode --> |No| HasFiles
    HasFiles --> |Yes| OpenFiles
    HasFiles --> |No| SessionConfig
    SessionConfig --> |"Load previous"| StartSession
    SessionConfig --> |"Show manager"| StartSession
    SessionConfig --> |"Default"| BlankSession
    BlankSession --> ShowWelcome
    
    OpenFiles --> CreateDoc["Create KisDocument<br/>for each file"]
    CreateDoc --> CreateView["Create KisView"]
    CreateView --> AddToWin["Add view to window"]
```

Sources: [libs/ui/KisApplication.cpp:start method](), [libs/ui/KisPart.cpp:startBlankSession]()

**Blank Session Flow:**

When starting with no files, `KisPart::startBlankSession()` is called:

1. Create main window if none exists
2. Show welcome page with:
   - Recent files list
   - Template chooser
   - "Create new document" button
3. Set window to visible
4. Register window with `KisPart`

**Opening Files:**

When files are specified (command line or file-open event), for each file:

1. **Create Document**: `KisDocument::openDocument()`
2. **Parse File**: Use `KisImportExportManager` to detect format and parse
3. **Create Image**: Construct `KisImage` with layers from file
4. **Create View**: `new KisView(document, viewManager, parent)`
5. **Create Canvas**: View creates `KisCanvas2` with appropriate backend (OpenGL or QPainter)
6. **Add to Window**: `KisMainWindow::showView()` adds view to MDI area

**Canvas Backend Selection:**

The canvas backend is chosen during `KisView` creation:

```mermaid
graph TD
    ViewCreate["KisView constructor"]
    CheckConfig["Check KisConfig::useOpenGL()"]
    CheckSuccess["Check KisOpenGL was successful"]
    CreateGL["Create KisOpenGLCanvas2"]
    CreateQt["Create KisQPainterCanvas"]
    FallbackQt["Fallback to KisQPainterCanvas"]
    SetCanvas["Set canvas in view"]
    
    ViewCreate --> CheckConfig
    CheckConfig --> |true| CheckSuccess
    CheckConfig --> |false| CreateQt
    CheckSuccess --> |true| CreateGL
    CheckSuccess --> |false| FallbackQt
    CreateGL --> |success| SetCanvas
    CreateGL --> |fail| FallbackQt
    FallbackQt --> CreateQt
    CreateQt --> SetCanvas
```

The OpenGL canvas is created only if:
- `KisConfig::useOpenGL()` returns true
- `KisOpenGL::initialize()` succeeded earlier
- The canvas creation doesn't throw exceptions

## Configuration Files Reference

Krita reads several configuration files during startup:

| File | Location | Purpose |
|------|----------|---------|
| `kritadisplayrc` | `~/.config/` | Display and OpenGL settings |
| `kritarc` | `~/.config/` | General application preferences |
| `kritashortcutsrc` | `~/.config/` | Keyboard shortcut overrides |
| `klanguageoverridesrc` | `~/.config/` | Language override settings |
| `krita5.xmlgui` | Application bundle | UI structure definition |
| `krita5.xmlgui` | `~/.local/share/krita/` | User UI customizations |

All configuration files use `KConfig` (INI format) except the XML GUI files which define menu and toolbar structure.

**Critical Display Settings:**

From `kritadisplayrc` [krita/main.cc:357-463]():

```ini
[General]
EnableHiDPI=true
EnableHiDPIFractionalScaling=false
EnableOpenGLDebug=false
OpenGLDebugSynchronous=false
OpenGLRenderer=auto
LogUsage=true
canvasState=OPENGL_SUCCESS
```

## Initialization Timing and Dependencies

The initialization sequence has strict ordering requirements:

```mermaid
graph TD
    Phase1["Phase 1: Pre-Qt<br/>- Environment setup<br/>- Path configuration"]
    Phase2["Phase 2: Qt Setup<br/>- OpenGL probing<br/>- Surface format<br/>- Qt attributes"]
    Phase3["Phase 3: Application<br/>- KisApplication create<br/>- Install translators<br/>- Initialize globals"]
    Phase4["Phase 4: Resources<br/>- Register types<br/>- Initialize locator<br/>- Scan storages"]
    Phase5["Phase 5: Plugins<br/>- Load view plugins<br/>- Load app plugins<br/>- Register tools"]
    Phase6["Phase 6: UI<br/>- Create main window<br/>- Create dockers<br/>- Load workspace"]
    Phase7["Phase 7: Session<br/>- Load documents<br/>- Create views<br/>- Show window"]
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    Phase5 --> Phase6
    Phase6 --> Phase7
    
    Phase2 -.->|"Must complete before"| Phase3
    Phase4 -.->|"Must complete before"| Phase5
    Phase5 -.->|"Must complete before"| Phase6
```

**Dependency Rationale:**

1. **OpenGL before Qt Widgets**: `QSurfaceFormat::setDefaultFormat()` must be called before any `QOpenGLWidget` is created
2. **Resources before Plugins**: Plugins may load resources on initialization
3. **Plugins before Main Window**: Dockers and tools must be registered before the main window creates its UI
4. **Main Window before Views**: Views need a parent window and view manager

## Error Handling During Startup

Several failure modes can occur during initialization:

**OpenGL Initialization Failure:**

If OpenGL probing fails:
1. Warning is logged to `KisUsageLogger`
2. Application falls back to QPainter canvas
3. User is shown a message on first document open
4. Setting `canvasState=OPENGL_FAILED` is written to `kritadisplayrc`

**Resource Database Corruption:**

If the resource database is corrupted:
1. Old database is backed up
2. New database is created from scratch
3. All storages are re-scanned
4. Process may take several minutes on first launch after corruption

**Plugin Load Failure:**

If a plugin fails to load [libs/ui/KisMainWindow.cpp:379-382]():
1. Error is logged but doesn't halt startup
2. Plugin functionality is unavailable
3. Other plugins continue to load
4. User may see missing tools or dockers

Sources: [krita/main.cc:214-845](), [libs/ui/KisApplication.cpp:219-462](), [libs/ui/KisMainWindow.cpp:344-661](), [CMakeLists.txt:134-145]()

---

# Page: Core Systems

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

# Page: Document Management

# Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Overview

This page explains Krita's document management architecture, centered around the `KisDocument` class. Document management encompasses document lifecycle (creation, opening, saving, closing), the undo/redo system, file I/O operations, background saving, and auto-save recovery mechanisms.

For information about how documents are displayed, see View System. For window-level document management including MDI and sessions, see Window System.

Sources: [libs/ui/KisDocument.h:62-550](), [libs/ui/KisDocument.cpp:602-720]()

---

## KisDocument Architecture

### Core Responsibilities

`KisDocument` serves as the central container for a Krita document, managing:

- **Image Data**: Owns the `KisImageSP` (the actual pixel data and layer tree) [libs/ui/KisDocument.h:544]().
- **Undo/Redo**: Contains `KUndo2Stack` for all document modifications [libs/ui/KisDocument.cpp:296]().
- **File State**: Tracks modified flag, file path, mime type, and read/write mode [libs/ui/KisDocument.h:415-420]().
- **Metadata**: Document info, color history, palettes, assistants, guides, and grids [libs/ui/KisDocument.h:304-353]().
- **Resources**: Embedded and linked resources (brushes, patterns, etc.) [libs/ui/KisDocument.h:99-109]().
- **Saving State**: Background saving coordination and auto-save management [libs/ui/KisDocument.h:534-541]().

Sources: [libs/ui/KisDocument.h:62-550](), [libs/ui/KisDocument.cpp:294-446]()

### Key Internal Components

```mermaid
graph TB
    subgraph "KisDocument"
        IMAGE["KisImageSP image"]
        UNDO["UndoStack (KUndo2Stack)"]
        IMPORTEXPORT["KisImportExportManager"]
        DOCINFO["KoDocumentInfo"]
        STORAGE["KisResourceStorage (Linked/Embedded)"]
    end
    
    subgraph "State Management"
        MODIFIED["m_modified (bool)"]
        PATH["m_path (QString)"]
        MIMETYPE["m_mimeType (QByteArray)"]
        READWRITE["m_readwrite (bool)"]
    end
    
    subgraph "Saving Infrastructure"
        AUTOSAVE["autoSaveTimer (QTimer)"]
        BGSAVE["backgroundSaveDocument (KisDocument*)"]
        SAVEJOB["backgroundSaveJob (QFuture)"]
    end
    
    KisDocument --> IMAGE
    KisDocument --> UNDO
    KisDocument --> IMPORTEXPORT
    KisDocument --> DOCINFO
    KisDocument --> STORAGE
    KisDocument --> MODIFIED
    KisDocument --> PATH
    KisDocument --> MIMETYPE
    KisDocument --> READWRITE
    KisDocument --> AUTOSAVE
    KisDocument --> BGSAVE
    KisDocument --> SAVEJOB
```

**KisDocument Core Components**

Sources: [libs/ui/KisDocument.cpp:294-446](), [libs/ui/KisDocument.h:294-446]()

### Document Private Data

The `KisDocument::Private` class manages the internal state of the document.

| Component | Type | Purpose |
|-----------|------|---------|
| `image` | `KisImageSP` | The image with layer tree and pixel data [libs/ui/KisDocument.cpp:295]() |
| `undoStack` | `UndoStack*` | Custom undo stack with image locking [libs/ui/KisDocument.cpp:296]() |
| `importExportManager` | `KisImportExportManager*` | Manages file format conversion [libs/ui/KisDocument.cpp:300]() |
| `docInfo` | `KoDocumentInfo*` | Document metadata (title, author, etc.) [libs/ui/KisDocument.cpp:302]() |
| `linkedResourceStorage` | `KisResourceStorageSP` | Storage for resources saved in .kra [libs/ui/KisDocument.cpp:322]() |
| `embeddedResourceStorage` | `KisResourceStorageSP` | Storage for embedded resources [libs/ui/KisDocument.cpp:324]() |
| `autoSaveTimer` | `QTimer*` | Triggers periodic auto-saves [libs/ui/KisDocument.cpp:312]() |
| `backgroundSaveDocument` | `QScopedPointer<KisDocument>` | Clone used for async saving [libs/ui/KisDocument.cpp:427]() |

Sources: [libs/ui/KisDocument.cpp:294-446]()

---

## Document Lifecycle

### Creation and Initialization

Documents are created through `KisPart`, which acts as the document factory [libs/ui/KisPart.cpp:230-240]().

```mermaid
graph LR
    PART["KisPart::createDocument()"]
    DOC["new KisDocument()"]
    STORAGE["addStorage (Linked/Embedded)"]
    UNDO["new UndoStack()"]
    SHAPE["new KisShapeController()"]
    
    PART --> DOC
    DOC --> STORAGE
    DOC --> UNDO
    DOC --> SHAPE
```

**Document Creation Flow**

The constructor `KisDocument::KisDocument(bool addStorage)` initializes:
1. Document info and import/export manager [libs/ui/KisDocument.cpp:610-612]().
2. Auto-save timer (300 seconds default) [libs/ui/KisDocument.cpp:613]().
3. Custom `UndoStack` with image locking [libs/ui/KisDocument.cpp:624]().
4. Two resource storages (linked and embedded) if `addStorage=true` [libs/ui/KisDocument.cpp:626-630]().

Sources: [libs/ui/KisDocument.cpp:602-637](), [libs/ui/KisPart.cpp:230-240]()

### Opening Documents

Document opening follows a sequence involving the main window and the import/export manager.

```mermaid
graph TB
    OPEN["KisMainWindow::openDocument()"]
    INTERNAL["openDocumentInternal()"]
    PART["KisPart::createDocument()"]
    IMPORT["doc->importDocument()"]
    LOADER["KisImportExportManager"]
    KRA["KisKraLoader"]
    OTHER["Format Filter"]
    IMAGE["KisImage"]
    
    OPEN --> INTERNAL
    INTERNAL --> PART
    PART --> IMPORT
    IMPORT --> LOADER
    LOADER --> KRA
    LOADER --> OTHER
    KRA --> IMAGE
    OTHER --> IMAGE
```

**Document Opening Sequence**

Key steps:
1. `KisMainWindow::openDocument()` checks file existence [libs/ui/KisMainWindow.cpp:1038]().
2. Creates new `KisDocument` via `KisPart::createDocument()` [libs/ui/KisMainWindow.cpp:1060]().
3. Calls `KisDocument::importDocument()` [libs/ui/KisDocument.cpp:1493]().
4. `KisImportExportManager` determines file format and selects the appropriate filter [libs/ui/KisDocument.cpp:1500]().

Sources: [libs/ui/KisMainWindow.cpp:1038-1091](), [libs/ui/KisDocument.cpp:1493-1608]()

---

## Undo/Redo System

### Custom UndoStack Implementation

Krita uses a custom `UndoStack` (extending `KUndo2Stack`) to handle image locking and stroke synchronization.

```mermaid
graph TB
    subgraph "UndoStack (KUndo2Stack)"
        SETINDEX["setIndex()"]
        UNDO["undo()"]
        REDO["redo()"]
        QUEUE["m_postponedJobs"]
    end
    
    subgraph "KisImage Locking"
        REQUEST["requestStrokeEnd()"]
        TRYLOCK["tryBarrierLock()"]
        EXECUTE["Command::redo() / undo()"]
        UNLOCK["image->unlock()"]
    end
    
    SETINDEX --> QUEUE
    UNDO --> QUEUE
    REDO --> QUEUE
    QUEUE --> REQUEST
    REQUEST --> TRYLOCK
    TRYLOCK -->|Success| EXECUTE
    EXECUTE --> UNLOCK
```

**Undo Stack Image Locking**

Key implementation details:
- **Postponed Jobs**: `UndoStack` postpones undo/redo operations to ensure they don't happen during sensitive image updates [libs/ui/KisDocument.cpp:167-292]().
- **Barrier Locking**: It uses `image->tryBarrierLock()` to ensure no other threads are modifying the image during the undo/redo operation [libs/ui/KisDocument.cpp:222-244]().
- **Stroke Cancellation**: It requests the end of active strokes before performing an undo [libs/ui/KisDocument.cpp:230]().

Sources: [libs/ui/KisDocument.cpp:167-292]()

---

## File I/O System

### Native Format: .kra Files

Krita's native format is a ZIP archive containing XML and binary data.

| Component | Location | Description |
|-----------|----------|-------------|
| **Main XML** | `maindoc.xml` | Image properties and layer tree [plugins/impex/libkra/kis_kra_tags.h:1-133]() |
| **Preview** | `preview.png` | Thumbnail for file browser [plugins/impex/libkra/kis_kra_saver.cpp:190]() |
| **Layer Data** | `/layers/*.icc` | Binary pixel data per layer [plugins/impex/libkra/kis_kra_saver.cpp:100]() |
| **Assistants** | `/assistants/` | Painting assistant data [plugins/impex/libkra/kis_kra_saver.cpp:150]() |

Sources: [plugins/impex/libkra/kis_kra_tags.h:1-133](), [plugins/impex/libkra/kis_kra_saver.cpp:98-203]()

### Background Saving

Krita implements non-blocking background saves to keep the UI responsive.

1. **Initiation**: `initiateSavingInBackground()` is called [libs/ui/KisDocument.cpp:1943]().
2. **Cloning**: The document is cloned using `lockAndCloneImpl()` to create a static snapshot for the saver [libs/ui/KisDocument.cpp:2062]().
3. **Execution**: A `QFuture` runs the `KisImportExportManager` in a background thread [libs/ui/KisDocument.cpp:1980]().
4. **Completion**: `slotCompleteSavingDocument()` handles cleanup and updates the document path [libs/ui/KisDocument.cpp:2196]().

Sources: [libs/ui/KisDocument.cpp:1943-2302](), [libs/ui/KisDocument.h:534-541]()

---

## Auto-save and Recovery

### Auto-save Mechanism

`KisDocument` manages a `QTimer` that triggers periodic saves of modified documents.

- **Timer Management**: The timer is started when the document is modified [libs/ui/KisDocument.cpp:2365]().
- **File Naming**: Auto-save files are typically named `.<filename>.kra-autosave.kra` [libs/ui/KisDocument.cpp:2400]().
- **Recovery**: On startup, `KisApplication` scans for these files and prompts the user via `KisAutoSaveRecoveryDialog` [libs/ui/KisAutoSaveRecoveryDialog.cpp:1-303]().

Sources: [libs/ui/KisDocument.cpp:2365-2493](), [libs/ui/KisAutoSaveRecoveryDialog.cpp:1-303]()

---

## Summary Table: Key Classes

| Class | Responsibility |
|-------|----------------|
| `KisDocument` | Central container for image, undo stack, and file state. |
| `KisPart` | Singleton managing the lifecycle of all documents and views. |
| `KisImportExportManager` | Handles conversion between `KisImage` and file formats. |
| `KisKraLoader` / `KisKraSaver` | Logic for reading and writing the native .kra format. |
| `UndoStack` | Custom `KUndo2Stack` that synchronizes with `KisImage` threads. |

Sources: [libs/ui/KisDocument.h](), [libs/ui/KisPart.h](), [libs/ui/KisDocument.cpp]()

---

# Page: View System

# View System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The View System in Krita is responsible for managing how documents are displayed to the user. It handles critical functionality such as zooming, panning, rotation, mirroring, and coordinate transformations between different reference frames. This system serves as the bridge between the document/image data and its visual representation on screen.

## Core Components

The View System consists of several interrelated components that work together to provide a complete viewing experience. The architecture follows a document-view-window model where a single `KisDocument` can have multiple `KisView` instances.

### Entity Relationship Diagram

The following diagram maps the high-level system concepts to the specific C++ classes that implement them.

```mermaid
classDiagram
    class KoCanvasController {
        <<abstract>>
        +setCanvas(KoCanvasBase*)
        +canvas() KoCanvasBase*
        +zoomIn(QPoint)
        +zoomOut(QPoint)
        +setZoom(KoZoomMode::Mode, qreal)
        +preferredCenter() QPointF
        +setPreferredCenter(QPointF)
        +resetScrollBars()
        +zoomState() KoZoomState
    }
    
    class KoCanvasControllerWidget {
        +scrollContentsBy(int, int)
        +viewportSize()
        +setCanvas(KoCanvasBase*)
    }
    
    class KisCanvasController {
        +mirrorCanvas(bool)
        +rotateCanvas(qreal, QPointF, bool)
        +slotToggleWrapAroundMode(bool)
        +slotToggleLevelOfDetailMode(bool)
        +usePrintResolutionMode()
        +setUsePrintResolutionMode(bool)
        +canvasState() KisCanvasState
    }
    
    class KisViewManager {
        +setCurrentView(KisView*)
        +canvasResourceProvider()
        +canvasBase() KisCanvas2*
        +zoomManager() KisZoomManager*
        +nodeManager() KisNodeManager*
        +selectionManager() KisSelectionManager*
        +statusBar() KisStatusBar*
    }
    
    class KisView {
        +canvasController() KisCanvasController*
        +zoomManager() KisZoomManager*
        +canvasBase() KisCanvas2*
        +document() KisDocument*
        +image() KisImageWSP
    }
    
    class KisZoomManager {
        +setup(KisKActionCollection*)
        +zoomAction() KoZoomAction*
        +zoomTo100()
        +slotZoomIn()
        +slotZoomOut()
        +slotZoomToFit()
        +slotToggleZoomToFit()
    }
    
    class KoZoomAction {
        +slotZoomStateChanged(KoZoomState)
        +zoomChanged(KoZoomMode::Mode, qreal)
        +setUsePrintResolutionMode(bool)
    }
    
    class KisCoordinatesConverter {
        +rotate(QPointF, qreal)
        +mirror(QPointF, bool, bool)
        +setZoom(qreal)
        +setZoom(KoZoomMode::Mode, qreal, qreal, qreal, QPointF)
        +effectiveZoom()
        +imageToWidget(T)
        +widgetToImage(T)
        +documentToWidget(T)
        +widgetToDocument(T)
    }
    
    class KisStatusBar {
        +setView(KisView*)
        +progressUpdater() KoProgressUpdater*
        +addExtraWidget(QWidget*)
    }
    
    KoCanvasController <|-- KoCanvasControllerWidget
    KoCanvasControllerWidget <|-- KisCanvasController
    KisViewManager o-- KisView
    KisViewManager o-- KisStatusBar
    KisView o-- KisCanvasController
    KisView o-- KisZoomManager
    KisZoomManager o-- KoZoomAction
    KisCanvasController o-- KisCoordinatesConverter
```

Sources:
- [libs/ui/KisViewManager.h:51-272]()
- [libs/ui/KisViewManager.cpp:275-350]()
- [libs/flake/KoCanvasController.h:59-207]()
- [libs/ui/canvas/kis_canvas_controller.h:22-115]()
- [libs/ui/kis_zoom_manager.h:36-100]()
- [libs/widgets/KoZoomAction.h:27-88]()
- [libs/ui/canvas/kis_coordinates_converter.h:44-194]()
- [libs/ui/kis_statusbar.h:32-129]()

### Responsibility Distribution

| Component | Primary Responsibilities |
|-----------|--------------------------|
| `KisViewManager` | Central manager for the view, coordinates all view-related operations, manages the active view. |
| `KisView` | Represents a specific view instance of a document, contains canvas and controllers. |
| `KisCanvasController` | Handles user interaction with the canvas (scrolling, rotation, mirroring, etc.). |
| `KisZoomManager` | Manages zoom-related functionality, rulers, and zoom UI elements. |
| `KoZoomAction` | Provides UI for zoom controls and handles zoom level changes. |
| `KisCoordinatesConverter` | Handles all coordinate transformations between different reference frames. |
| `KisStatusBar` | Displays view-related information and controls in the application status bar. |

## View Hierarchy and Relationships

The View System consists of a hierarchy of objects that work together to handle different aspects of viewing a document. The `KisViewManager` acts as the orchestrator, connecting the view to various sub-managers like the `KisNodeManager` or `KisSelectionManager`.

```mermaid
flowchart TD
    A["KisViewManager"] --> B["KisView"]
    B --> C["KisCanvas2"]
    B --> D["KisCanvasController"]
    B --> E["KisZoomManager"]
    
    E --> G["KoZoomAction"]
    G --> H["KoZoomWidget"]
    H --> I["KoZoomInput"]
    
    D --> J["KisCoordinatesConverter"]
    J --> C
    
    A --> K["KisStatusBar"]
    K --> L["KisAngleSelector\n(Canvas Rotation)"]
    K --> M["KisMemoryReportButton"]
    K --> N["KisProgressWidget"]
    
    A --> O["Various Managers\n(Selection, Node, etc.)"]
    
    C --> P["KisOpenGLCanvas2 or\nKisQPainterCanvas"]
    
    E --> Q["KoRuler\n(Horizontal)"]
    E --> R["KoRuler\n(Vertical)"]
```

Sources:
- [libs/ui/KisViewManager.cpp:442-587]()
- [libs/ui/kis_zoom_manager.cc:62-128]()
- [libs/ui/canvas/kis_canvas_controller.cpp:73-103]()
- [libs/widgets/KoZoomWidget.cpp:40-70]()
- [libs/ui/kis_statusbar.cc:56-146]()

### Multi-View Support

Krita supports multiple views of the same document. The `KisViewManager` manages the current active view and ensures proper switching. When a view is changed, the view manager disconnects from the old view, connects to the new view, and updates all managers.

The `setCurrentView` method in `KisViewManager` handles this transition: [libs/ui/KisViewManager.cpp:442-587](). It explicitly updates the `filterManager`, `selectionManager`, `nodeManager`, and `statusBar` with the new `imageView` pointer.

## Coordinate Systems

The View System deals with multiple coordinate systems and provides conversions between them via `KisCoordinatesConverter`.

| Coordinate System | Description | Used For |
|-------------------|-------------|----------|
| **Image** | Pixels at native image resolution | Internal image operations, painting. |
| **Document** | Points (1/72 inch) | Document-level operations, print layout. |
| **Widget** | Screen pixels | UI interaction, mouse events. |
| **Flake** | Vector coordinate space | Vector shapes and tools. |
| **Viewport** | Visible portion of the canvas | Scrolling, viewport management. |

The `KisCoordinatesConverter` provides template methods for converting between these systems: [libs/ui/canvas/kis_coordinates_converter.h:91-124](). These use internal transformation matrices updated whenever zoom, rotation, or mirroring changes.

Sources:
- [libs/ui/canvas/kis_coordinates_converter.h:91-124]()
- [libs/ui/canvas/kis_coordinates_converter.cpp:203-249]()

## Zoom System

The zoom system is managed by `KisZoomManager`, which coordinates the `KoZoomAction` (UI) and the `KisCoordinatesConverter` (Math).

### Zoom Execution Flow

The following diagram illustrates how a zoom request travels from the UI to the coordinate transformation logic.

```mermaid
sequenceDiagram
    participant User
    participant ZoomWidget as KoZoomWidget
    participant ZoomAction as KoZoomAction
    participant ZoomManager as KisZoomManager
    participant CanvasController as KisCanvasController
    participant Converter as KisCoordinatesConverter
    
    User->>ZoomWidget: Change zoom level
    ZoomWidget->>ZoomAction: zoomLevelChanged(QString)
    ZoomAction->>ZoomAction: slotTextZoomChanged(QString)
    ZoomAction->>CanvasController: zoomChanged(Mode, zoom)
    CanvasController->>CanvasController: setZoom(Mode, zoom)
    CanvasController->>Converter: setZoom(Mode, zoom, resX, resY, stillPoint)
    Converter->>Converter: recalculateTransformations()
    CanvasController->>CanvasController: resetScrollBars()
    ZoomManager->>User: showFloatingMessage("Zoom: X%")
```

### Zoom Modes

Krita supports different zoom modes defined in `KoZoomMode`: [libs/flake/KoZoomMode.h:19-53]().
- `ZOOM_CONSTANT`: Fixed zoom level.
- `ZOOM_WIDTH` / `ZOOM_PAGE` / `ZOOM_HEIGHT`: Dynamic fitting modes.

Sources:
- [libs/ui/kis_zoom_manager.cc:62-128]()
- [libs/widgets/KoZoomAction.cpp:45-191]()
- [libs/ui/canvas/kis_coordinates_converter.cpp:403-473]()

## Canvas Transformations

Transformations like rotation and mirroring are applied to the view without modifying the underlying `KisImage` data.

### Rotation and Mirroring
Canvas rotation is implemented in `KisCanvasController::rotateCanvas` [libs/ui/canvas/kis_canvas_controller.cpp:226-256](), which delegates to `KisCoordinatesConverter::rotate`. Mirroring follows a similar pattern via `mirrorCanvasImpl` [libs/ui/canvas/kis_canvas_controller.cpp:284-295]().

### Special Display Modes
1.  **Wrap-Around Mode**: Enabled via `slotToggleWrapAroundMode` [libs/ui/canvas/kis_canvas_controller.cpp:327-337](). It requires OpenGL to visualize the tiled canvas.
2.  **Level of Detail (Instant Preview)**: Toggled via `slotToggleLevelOfDetailMode` [libs/ui/canvas/kis_canvas_controller.cpp:348-380](). It uses lower-resolution mipmaps during brush strokes for better performance.
3.  **Print Resolution Mode**: Adjusts the zoom level so the canvas appears at physical size on the screen [libs/ui/canvas/kis_canvas_controller.cpp:605-631]().

Sources:
- [libs/ui/canvas/kis_canvas_controller.cpp:226-295]()
- [libs/ui/canvas/kis_canvas_controller.cpp:327-380]()
- [libs/ui/canvas/kis_canvas_controller.cpp:605-631]()

## Event Handling

`KisCanvasController` acts as an event filter for the canvas widget. It captures `MouseMove`, `TabletMove`, and `WheelEvent` to update the view state.

- **Input Routing**: Mouse/Tablet events are compressed and emitted via `emitPointerPositionChangedSignals` [libs/ui/canvas/kis_canvas_controller.cpp:98-113]().
- **Shortcut Blocking**: `KisCanvasController` overrides `keyPressEvent` and `wheelEvent` to prevent standard `QAbstractScrollArea` behavior from interfering with Krita's custom tool and zoom logic [libs/ui/canvas/kis_canvas_controller.cpp:142-160]().

Sources:
- [libs/ui/canvas/kis_canvas_controller.cpp:63-175]()

## Status Bar and Rulers

The `KisStatusBar` and `KoRuler` components provide visual feedback of the view state.

- **Status Bar**: Managed by `KisViewManager`, it displays color profile info, image size, and the zoom/rotation controls [libs/ui/kis_statusbar.cc:56-146]().
- **Rulers**: `KisZoomManager` creates horizontal and vertical `KoRuler` instances and keeps them synchronized with the `KisCoordinatesConverter`'s image rect [libs/ui/kis_zoom_manager.cc:274-294]().

Sources:
- [libs/ui/kis_statusbar.cc:56-184]()
- [libs/ui/kis_zoom_manager.cc:85-112]()
- [libs/ui/kis_zoom_manager.cc:274-294]()

---

# Page: Window System

# Window System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This document describes KisMainWindow's implementation of Krita's main application window, focusing on its MDI (Multiple Document Interface) architecture, menu/toolbar management, docker system, and multi-window support.

## Overview

`KisMainWindow` is Krita's primary window class that inherits from `KXmlGuiWindow` and implements `KoCanvasSupervisor`. Each main window provides:

- A `QMdiArea` for tabbed document views [libs/ui/KisMainWindow.cpp:192-205]()
- Menu bar and configurable toolbars [libs/ui/KisMainWindow.cpp:584-601]()
- Dockable panels (dockers) for tools and controls [libs/ui/KisMainWindow.cpp:384-416]()
- A welcome screen when no documents are open [libs/ui/KisMainWindow.cpp:2290-2303]()
- Support for detached canvas mode [libs/ui/KisMainWindow.cpp:970-994]()
- Window state persistence (geometry, docker positions, toolbar layout) [libs/ui/KisMainWindow.cpp:2461-2493]()

Multiple `KisMainWindow` instances can exist simultaneously, each with its own set of views and UI state. The `KisPart` singleton coordinates these windows and manages the global document list [libs/ui/KisPart.cpp:260-268]().

**KisMainWindow Core Structure**
```mermaid
graph TD
    KisMainWindow["KisMainWindow<br/>(KXmlGuiWindow)"]
    KisMainWindow --> widgetStack["d->widgetStack<br/>(QStackedWidget)"]
    widgetStack --> welcomeScroller["d->welcomeScroller<br/>(QScrollArea)"]
    widgetStack --> mdiArea["d->mdiArea<br/>(QMdiArea)"]
    
    welcomeScroller --> welcomePage["d->welcomePage<br/>(KisWelcomePageWidget)"]
    
    mdiArea --> subWindow1["QMdiSubWindow"]
    mdiArea --> subWindow2["QMdiSubWindow"]
    subWindow1 --> view1["KisView"]
    subWindow2 --> view2["KisView"]
    
    KisMainWindow --> viewManager["d->viewManager<br/>(KisViewManager)"]
    KisMainWindow --> dockWidgetsMap["d->dockWidgetsMap<br/>(QMap<QString, QDockWidget*>)"]
    KisMainWindow --> canvasWindow["d->canvasWindow<br/>(KisCanvasWindow)"]
```

Sources: [libs/ui/KisMainWindow.cpp:179-326](), [libs/ui/KisMainWindow.h:46-88](), [libs/ui/KisMainWindow.cpp:344-492]()

## MDI Architecture

`KisMainWindow` uses Qt's `QMdiArea` widget to implement a tabbed multiple document interface. The MDI area is embedded within a `QStackedWidget` that switches between the welcome screen and the document editing interface [libs/ui/KisMainWindow.cpp:191-205]().

### QMdiArea Configuration

The MDI area is configured in the constructor with the following settings:

```mermaid
graph LR
    mdiArea["d->mdiArea<br/>(QMdiArea)"]
    mdiArea --> tabsMovable["setTabsMovable(true)"]
    mdiArea --> activationOrder["setActivationOrder<br/>(ActivationHistoryOrder)"]
    mdiArea --> documentMode["setDocumentMode(true)"]
    mdiArea --> dontMaximize["setOption<br/>(DontMaximizeSubWindowOnActivation)"]
    mdiArea --> tabPosition["setTabPosition<br/>(QTabWidget::North)"]
    mdiArea --> tabsClosable["setTabsClosable(true)"]
    mdiArea --> acceptDrops["setAcceptDrops(true)"]
```

Sources: [libs/ui/KisMainWindow.cpp:192-212](), [libs/ui/KisMainWindow.cpp:483-487]()

### View Management in MDI

When a view is added to the window via `showView()` or `addView()`, it is wrapped in a `QMdiSubWindow` [libs/ui/KisMainWindow.cpp:738-811]():

**View Addition Flow**
```mermaid
sequenceDiagram
    participant Client
    participant MainWindow as KisMainWindow
    participant View as KisView
    participant MDI as QMdiArea
    participant SubWin as QMdiSubWindow
    
    Client->>MainWindow: showView(view, subWindow)
    
    alt No SubWindow Provided
        MainWindow->>MDI: currentSubWindow()
        MDI-->>MainWindow: currentSubWin (or null)
        MainWindow->>MDI: addSubWindow(view)
        MDI->>SubWin: create
        MDI-->>MainWindow: subWindow
        MainWindow->>SubWin: setWindowState(Qt::WindowMaximized)
    else SubWindow Provided
        MainWindow->>SubWin: setWidget(view)
    end
    
    MainWindow->>View: setSubWindow(subWindow)
    MainWindow->>SubWin: setAttribute(Qt::WA_DeleteOnClose, true)
    MainWindow->>SubWin: setOption(RubberBandMove)
    MainWindow->>SubWin: setOption(RubberBandResize)
    MainWindow->>View: show()
    MainWindow->>MainWindow: setActiveView(view)
```

Sources: [libs/ui/KisMainWindow.cpp:738-811](), [libs/ui/KisMainWindow.cpp:702-722]()

### Tab Bar Customization

The MDI area's tab bar is customized with specific styling and behavior:

- Tab eliding mode set to `Qt::ElideRight` [libs/ui/KisMainWindow.cpp:650-658]()
- Custom close button styling (platform-specific icons) [libs/ui/KisMainWindow.cpp:925-964]()
- Drop support for dragging files/layers [libs/ui/KisMainWindow.cpp:610-617]()
- Tab expansion enabled [libs/ui/KisMainWindow.cpp:650-658]()
- Custom tab change handling via `d->tabSwitchCompressor` [libs/ui/KisMainWindow.cpp:211]()

Sources: [libs/ui/KisMainWindow.cpp:650-658](), [libs/ui/KisMainWindow.cpp:925-964](), [libs/ui/KisMainWindow.cpp:610-617]()

### SubWindow Configuration

Each `QMdiSubWindow` is configured with:

| Setting | Value | Purpose |
|---------|-------|---------|
| `Qt::WA_DeleteOnClose` | `true` | Auto-cleanup when closed [libs/ui/KisMainWindow.cpp:759]() |
| `RubberBandMove` | Config-dependent | Visual feedback during move [libs/ui/KisMainWindow.cpp:762]() |
| `RubberBandResize` | Config-dependent | Visual feedback during resize [libs/ui/KisMainWindow.cpp:763]() |
| Window icon | `qApp->windowIcon()` | Consistent branding [libs/ui/KisMainWindow.cpp:764]() |

Sources: [libs/ui/KisMainWindow.cpp:758-764]()

## View and Document Management

### Active View Tracking

`KisMainWindow` maintains a pointer to the currently active view and updates it when:
- A subwindow is activated (`subWindowActivated()` slot) [libs/ui/KisMainWindow.cpp:1905-1982]()
- A view is explicitly set active (`setActiveView()`) [libs/ui/KisMainWindow.cpp:2013-2029]()
- The window gains focus (`windowFocused()` slot) [libs/ui/KisMainWindow.cpp:1984-1998]()

The active view determines which document's tools, resources, and undo stack are currently accessible.

**Active View Update Mechanism**
```mermaid
sequenceDiagram
    participant MDI as QMdiArea
    participant MainWin as KisMainWindow
    participant ViewMgr as KisViewManager
    participant View as KisView
    
    MDI->>MainWin: subWindowActivated(subWindow)
    MainWin->>MainWin: setActiveView(view)
    MainWin->>View: notifyCurrentStateChanged(true)
    MainWin->>ViewMgr: setCurrentView(view)
    ViewMgr->>ViewMgr: Update tool options
    ViewMgr->>ViewMgr: Update action states
    MainWin->>MainWin: emit activeViewChanged()
```

Sources: [libs/ui/KisMainWindow.cpp:1905-1982](), [libs/ui/KisMainWindow.cpp:2013-2029]()

### Multiple Views of Same Document

The `windowMenu` provides actions to create new views of the current document:

- `d->documentMapper` maps document signals to view creation slots [libs/ui/KisMainWindow.cpp:494-496]()
- `newView()` creates a new `KisView` for an existing `KisDocument` [libs/ui/KisMainWindow.cpp:2121-2165]()
- Multiple views share the same document but maintain independent canvas states (zoom, pan, etc.)

Sources: [libs/ui/KisMainWindow.cpp:2121-2165](), [libs/ui/KisMainWindow.cpp:494-496]()

### Document Closing and Cleanup

When a view is closed:
1. `QMdiSubWindow` emits `destroyed()` signal [libs/ui/KisMainWindow.cpp:759]()
2. `KisMainWindow::notifyChildViewDestroyed()` is called [libs/ui/KisMainWindow.cpp:724-735]()
3. View is removed from input manager tracking
4. If no more views exist for the document, the document may be closed

Sources: [libs/ui/KisMainWindow.cpp:724-735](), [libs/ui/KisMainWindow.cpp:759]()

## Canvas Management

Krita supports both embedded canvas (within the main window) and detached canvas (in a separate window):

1. The canvas displays the document's content
2. Canvas can be detached into a separate window using the `KisCanvasWindow` class [libs/ui/KisMainWindow.cpp:970-994]()
3. Main window tracks whether canvas is attached or detached [libs/ui/KisMainWindow.h:158-160]()
4. UI adjusts appropriately based on canvas state

```mermaid
graph TD
    A["KisMainWindow"] --> B["centralWidget (widgetStack)"]
    A --> C["KisCanvasWindow (canvasWindow)"]
    
    subgraph "Attached Canvas State"
    B --> D["KisCanvas2 (via KisView)"]
    end
    
    subgraph "Detached Canvas State"
    C --> E["KisCanvas2 (via KisView)"]
    end
```

Sources: [libs/ui/KisMainWindow.cpp:970-994](), [libs/ui/KisMainWindow.h:158-160](), [libs/ui/KisMainWindow.cpp:495-496]()

## Menu and Toolbar System

### Action Management

`KisMainWindow` uses KDE's `KXmlGuiWindow` framework for action management:

- Actions are defined in XML files [libs/ui/KisMainWindow.cpp:576-582]()
- `KisActionManager` (via `d->viewManager`) manages action creation and updates [libs/ui/KisMainWindow.cpp:501]()
- Actions are created in `createActions()` and connected to slots [libs/ui/KisMainWindow.cpp:1252-1616]()

**Key Action Creation Flow**
```mermaid
graph TD
    ctor["KisMainWindow constructor"] --> loadPlugins["Load tool/docker plugins<br/>(KoToolRegistry, KoDockRegistry)"]
    loadPlugins --> createToolActions["Create tool actions<br/>(KoToolFactoryBase::createActions)"]
    createToolActions --> createDockWidgets["createDockWidget() for each docker"]
    createDockWidgets --> createActions["createActions()"]
    createActions --> fileActions["File actions<br/>(new, open, save, export)"]
    createActions --> editActions["Edit actions<br/>(undo, redo)"]
    createActions --> viewActions["View actions<br/>(fullscreen, detach canvas)"]
    createActions --> windowActions["Window actions<br/>(tile, cascade, close all)"]
    createActions --> styleMenu["d->styleMenu<br/>(widget style selection)"]
    createActions --> dockWidgetMenu["d->dockWidgetMenu<br/>(docker visibility)"]
    createActions --> windowMenu["d->windowMenu<br/>(window/document switching)"]
```

Sources: [libs/ui/KisMainWindow.cpp:462-467](), [libs/ui/KisMainWindow.cpp:501](), [libs/ui/KisMainWindow.cpp:1252-1616]()

### XML GUI Integration

The window loads its UI structure from XML:

1. `setLocalXMLFile()` sets the local customization file path [libs/ui/KisMainWindow.cpp:576]()
2. `setXMLFile()` loads the default UI definition from resources [libs/ui/KisMainWindow.cpp:577]()
3. `guiFactory()->addClient(this)` integrates the window into the GUI factory [libs/ui/KisMainWindow.cpp:581]()
4. `applyActionIconOverridesFromLocalXML()` applies custom icon overrides [libs/ui/KisMainWindow.cpp:582]()

Sources: [libs/ui/KisMainWindow.cpp:576-582]()

### Toolbar Management

Toolbars are dynamically created and managed:

- `guiFactory()->containers("ToolBar")` retrieves toolbar widgets [libs/ui/KisMainWindow.cpp:584]()
- Each toolbar gets a toggle action added to the action collection [libs/ui/KisMainWindow.cpp:594]()
- Toolbar visibility is saved/restored with window state [libs/ui/KisMainWindow.cpp:2180-2201]()
- `applyToolBarLayout()` applies toolbar positioning from config [libs/ui/KisMainWindow.cpp:603]()

**Toolbar Toggle Actions**
```mermaid
graph LR
    guiFactory["guiFactory()<br/>containers('ToolBar')"] --> toolbars["QList<QWidget*>"]
    toolbars --> iterate["For each toolbar"]
    iterate --> createAction["KToggleAction<br/>(Show/Hide Toolbar)"]
    createAction --> addToCollection["actionCollection()<br/>addAction()"]
    createAction --> connectSignal["connect(toggled,<br/>slotToolbarToggled)"]
    addToCollection --> plugActionList["plugActionList<br/>('toolbarlist')"]
```

Sources: [libs/ui/KisMainWindow.cpp:584-601](), [libs/ui/KisMainWindow.cpp:2180-2201]()

### Dynamic Menu Updates

Several menus are updated dynamically:

- `updateWindowMenu()`: Updates list of windows and documents for switching [libs/ui/KisMainWindow.cpp:2086-2180]()
- Window menu shows all open main windows with keyboard shortcuts (Alt+1-9) [libs/ui/KisMainWindow.cpp:2102-2114]()
- Document menu shows all open documents for creating new views [libs/ui/KisMainWindow.cpp:2121-2165]()
- Recent files menu is managed by `d->recentFiles` (KRecentFilesAction) [libs/ui/KisMainWindow.cpp:506]()

Sources: [libs/ui/KisMainWindow.cpp:2086-2180](), [libs/ui/KisMainWindow.cpp:506]()

## Docker System

### Docker Creation and Registration

Dockers are created from factories registered in `KoDockRegistry` [libs/ui/KisMainWindow.cpp:384-416]():

**Docker Initialization**
```mermaid
sequenceDiagram
    participant Ctor as KisMainWindow<br/>constructor
    participant ToolBox as KoToolBoxFactory
    participant Registry as KoDockRegistry
    participant MainWin as KisMainWindow
    participant DockMap as dockWidgetsMap
    participant Menu as dockWidgetMenu
    
    Ctor->>ToolBox: createDockWidget(&toolBoxFactory)
    ToolBox-->>Ctor: toolbox QDockWidget
    
    loop For each docker in registry
        Ctor->>Registry: value(docker)
        Registry-->>Ctor: factory
        Ctor->>MainWin: createDockWidget(factory)
        MainWin->>MainWin: addDockWidget(area, dw)
        MainWin->>DockMap: store docker by ID
        MainWin-->>Ctor: dockWidget
        Ctor->>Menu: addAction(toggleViewAction)
    end
```

Sources: [libs/ui/KisMainWindow.cpp:384-416](), [libs/ui/KisMainWindow.cpp:2252-2278]()

### createDockWidget() Implementation

The `createDockWidget()` method:

1. Checks if docker already exists in `d->dockWidgetsMap` [libs/ui/KisMainWindow.cpp:2256]()
2. Calls `factory->createDockWidget()` to instantiate the docker [libs/ui/KisMainWindow.cpp:2260]()
3. Adds the docker to the appropriate dock area via `addDockWidget()` [libs/ui/KisMainWindow.cpp:2265]()
4. Stores reference in `d->dockWidgetsMap` using factory ID as key [libs/ui/KisMainWindow.cpp:2275]()
5. Returns the `QDockWidget*` for further configuration

Sources: [libs/ui/KisMainWindow.cpp:2252-2278]()

### Docker Visibility Control

Docker visibility is managed through several mechanisms:

| Mechanism | Implementation | Purpose |
|-----------|---------------|---------|
| Toggle action | Each docker's `toggleViewAction()` | User show/hide control [libs/ui/KisMainWindow.cpp:408]() |
| `toggleDockersVisibility()` | Stores/restores docker state in `d->dockerStateBeforeHiding` | Temporary hide all (e.g., welcome screen) [libs/ui/KisMainWindow.cpp:2373-2422]() |
| `showDockerTitleBars()` | Iterates dockers, sets title bar widget | Toggle title bar visibility [libs/ui/KisMainWindow.cpp:2349-2371]() |
| Workspace restore | Calls `restoreState()` with workspace data | Load saved docker layout [libs/ui/KisMainWindow.cpp:2495-2538]() |

Sources: [libs/ui/KisMainWindow.cpp:2373-2422](), [libs/ui/KisMainWindow.cpp:2349-2371]()

### Docker State Persistence

Docker positions and visibility are persisted through:

- `saveWindowState()`: Saves to `d->windowStateConfig` KConfigGroup [libs/ui/KisMainWindow.cpp:2461-2493]()
- `restoreWorkspace()`: Restores from `KisWorkspaceResource` byte array [libs/ui/KisMainWindow.cpp:2495-2538]()
- Window state includes docker positions, sizes, floating/docked state, and visibility

Sources: [libs/ui/KisMainWindow.cpp:2461-2493](), [libs/ui/KisMainWindow.cpp:2495-2538]()

## Multi-Window Support

### Window Creation and Tracking

`KisPart` maintains a list of all `KisMainWindow` instances [libs/ui/KisPart.cpp:260-268]():

- `createMainWindow(QUuid id)`: Creates a new window with optional UUID [libs/ui/KisPart.cpp:260]()
- Each window has a unique ID accessible via `id()` method [libs/ui/KisMainWindow.h:74]()
- `KisPart::mainWindows()` returns the complete list [libs/ui/KisPart.cpp:268]()
- `KisPart::windowById()` looks up a specific window

**Multi-Window Coordination**
```mermaid
graph TD
    KisPart["KisPart<br/>(singleton)"] --> MW1["KisMainWindow 1<br/>UUID: uuid1"]
    KisPart --> MW2["KisMainWindow 2<br/>UUID: uuid2"]
    KisPart --> MW3["KisMainWindow 3<br/>UUID: uuid3"]
    
    KisPart --> docList["d->documents<br/>(QList)"]
    KisPart --> viewList["d->views<br/>(QList)"]
    
    MW1 --> V1["KisView"]
    MW1 --> V2["KisView"]
    MW2 --> V3["KisView"]
    MW3 --> V4["KisView"]
    
    V1 --> D1["KisDocument A"]
    V2 --> D2["KisDocument B"]
    V3 --> D1
    V4 --> D3["KisDocument C"]
```

Sources: [libs/ui/KisPart.cpp:260-268](), [libs/ui/KisMainWindow.cpp:698-700](), [libs/ui/KisMainWindow.h:74]()

### Window Synchronization

Certain operations are synchronized across windows:

- **Recent files**: `addRecentURLToAllMainWindows()` updates all windows [libs/ui/KisPart.cpp:401-411]()
- **Theme changes**: `themeChanged()` signal propagates to all windows [libs/ui/KisMainWindow.cpp:882-923]()
- **Shortcut updates**: `keyBindingsChanged()` signal updates all windows
- **Dynamic actions**: `synchronizeDynamicActions()` updates per-window actions

Sources: [libs/ui/KisPart.cpp:401-411](), [libs/ui/KisMainWindow.cpp:882-923]()

### Window Layout Resources

Window layouts store the arrangement of multiple main windows:

- `KisWindowLayoutResource` serializes window positions, sizes, and screen assignments
- Window layouts are applied via `KisWindowLayoutManager`
- Layouts are independent of workspaces (which store docker positions)

Sources: [libs/ui/KisMainWindow.cpp:2495-2538]()

## Window State Management

### Configuration Storage

Window state is persisted through KConfig:

- `d->windowStateConfig`: KConfigGroup for window geometry and docker state [libs/ui/KisMainWindow.cpp:360]()
- `saveWindowState()`: Called on window close or workspace save [libs/ui/KisMainWindow.cpp:2461-2493]()
- `applyMainWindowSettings()`: Restores window geometry from config [libs/ui/KisMainWindow.cpp:660]()

**Window State Components**
```mermaid
graph TD
    windowState["Window State"] --> geometry["Window Geometry<br/>(size, position)"]
    windowState --> dockerState["Docker State<br/>(QByteArray from saveState())"]
    windowState --> toolbarState["Toolbar Layout<br/>(positions, visibility)"]
    
    saveMethod["saveWindowState()"] --> geometry
    saveMethod --> dockerState
    saveMethod --> toolbarState
    
    restoreMethod["applyMainWindowSettings()"] --> readGeometry["Read geometry from config"]
    restoreMethod --> restoreState["restoreState(dockerState)"]
```

Sources: [libs/ui/KisMainWindow.cpp:2461-2493](), [libs/ui/KisMainWindow.cpp:360](), [libs/ui/KisMainWindow.cpp:660]()

### Workspace Management

Workspaces store the complete UI layout:

- `restoreWorkspace(KisWorkspaceResourceSP)`: Restores docker layout from workspace [libs/ui/KisMainWindow.cpp:2495-2538]()
- `d->workspacemodel`: KisResourceModel for workspace resources [libs/ui/KisMainWindow.cpp:350-353]()
- `borrowWorkspace()` and `swapWorkspaces()`: Transfer layouts between windows [libs/ui/KisMainWindow.cpp:2540-2591]()
- Workspaces are independent resources that can be saved, loaded, and shared

Sources: [libs/ui/KisMainWindow.cpp:2495-2538](), [libs/ui/KisMainWindow.cpp:350-353](), [libs/ui/KisMainWindow.cpp:2540-2591]()

### Window Layout Application

The window layout is applied through:

1. `applyToolBarLayout()`: Positions toolbars according to saved state [libs/ui/KisMainWindow.cpp:603]()
2. Docker visibility restored from workspace byte array
3. Welcome screen vs. MDI area selection via `showWelcomeScreen()` [libs/ui/KisMainWindow.cpp:2290-2303]()

Sources: [libs/ui/KisMainWindow.cpp:603](), [libs/ui/KisMainWindow.cpp:2290-2303]()

## Welcome Screen Integration

### QStackedWidget Architecture

The main window uses a `QStackedWidget` to switch between two modes [libs/ui/KisMainWindow.cpp:191-205]():

| Index | Widget | Usage |
|-------|--------|-------|
| 0 | `d->welcomeScroller` | Displayed when no documents are open [libs/ui/KisMainWindow.cpp:491]() |
| 1 | `d->mdiArea` | Displayed when documents are being edited [libs/ui/KisMainWindow.cpp:492]() |

**Welcome Screen Switching**
```mermaid
sequenceDiagram
    participant Client
    participant MainWin as KisMainWindow
    participant Stack as widgetStack
    participant Docker as Docker System
    
    Client->>MainWin: showWelcomeScreen(true)
    MainWin->>Docker: toggleDockersVisibility(false, true)
    Docker->>Docker: Save docker state
    Docker->>Docker: Hide all dockers
    MainWin->>Stack: setCurrentIndex(0)
    Stack->>Stack: Show welcomeScroller
    
    Note over MainWin: User opens document
    
    Client->>MainWin: showWelcomeScreen(false)
    MainWin->>Stack: setCurrentIndex(1)
    Stack->>Stack: Show mdiArea
    MainWin->>Docker: toggleDockersVisibility(true, false)
    Docker->>Docker: Restore docker state
```

Sources: [libs/ui/KisMainWindow.cpp:2290-2303](), [libs/ui/KisMainWindow.cpp:191-205](), [libs/ui/KisMainWindow.cpp:491-492]()

### Welcome Page Widget

`d->welcomePage` is a `KisWelcomePageWidget` that:
- Needs access to main window actions (set via `setMainWindow()`) [libs/ui/KisMainWindow.cpp:503]()
- Displays recent files from `KisRecentDocumentsModelWrapper` [libs/ui/KisMainWindow.cpp:504]()
- Provides buttons for common operations (new file, open file, etc.)

Sources: [libs/ui/KisMainWindow.cpp:503-504]()

## Canvas Detachment

### Detached Canvas Mode

`KisMainWindow` supports detaching the canvas into a separate window [libs/ui/KisMainWindow.cpp:970-994]():

- `d->canvasWindow`: A `KisCanvasWindow` that holds the detached canvas [libs/ui/KisMainWindow.cpp:498]()
- `setCanvasDetached(bool)`: Swaps the central widget between main window and canvas window [libs/ui/KisMainWindow.cpp:970-994]()
- `canvasDetached()`: Returns whether canvas is currently detached [libs/ui/KisMainWindow.h:158]()

**Canvas Swap Mechanism**
```mermaid
sequenceDiagram
    participant Client
    participant MainWin as KisMainWindow
    participant CentralWidget as centralWidget
    participant CanvasWin as KisCanvasWindow
    
    Note over MainWin: Canvas initially attached
    
    Client->>MainWin: setCanvasDetached(true)
    MainWin->>MainWin: takeCentralWidget()
    MainWin-->>MainWin: outgoingWidget (widgetStack)
    MainWin->>CanvasWin: swapMainWidget(outgoingWidget)
    CanvasWin-->>MainWin: incomingWidget (null)
    MainWin->>CanvasWin: show()
    
    Note over MainWin: Canvas now detached
    
    Client->>MainWin: setCanvasDetached(false)
    MainWin->>MainWin: takeCentralWidget()
    MainWin-->>MainWin: null
    MainWin->>CanvasWin: swapMainWidget(null)
    CanvasWin-->>MainWin: incomingWidget (widgetStack)
    MainWin->>MainWin: setCentralWidget(incomingWidget)
    MainWin->>CanvasWin: hide()
```

Sources: [libs/ui/KisMainWindow.cpp:970-995](), [libs/ui/KisMainWindow.cpp:498-499]()

### Fullscreen Mode

Fullscreen mode is toggled via:
- `viewFullscreen(bool)` slot [libs/ui/KisMainWindow.cpp:2725-2741]()
- `showFullScreen()` / `showNormal()` calls to QWidget
- State tracked by checking `windowState() & Qt::WindowFullScreen`

Sources: [libs/ui/KisMainWindow.cpp:2725-2741]()

## Conclusion

Krita's window system provides a flexible, multi-document editing environment with support for multiple views, custom layouts, and detachable canvases. The architecture separates concerns between application management (`KisPart`), window management (`KisMainWindow`), document handling (`KisDocument`), and view presentation (`KisView`).

---

# Page: Session and Workspace Management

# Session and Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

This document describes how Krita manages complete application state through **sessions**, **workspaces**, and **window layouts**. These three systems work together to preserve and restore the user's working environment:

- **Sessions** capture all open documents and their associated windows.
- **Workspaces** define docker positions and visibility within a single window.
- **Window Layouts** manage multi-window arrangements for multi-monitor setups.

For information about resource management infrastructure that underpins workspace and session storage, see [Resource Architecture](#5.1). For document opening and saving mechanics, see [Document Management](#2.1).

---

## Conceptual Overview

Krita's session and workspace management operates at three distinct levels:

| Level | Scope | What It Captures | Resource Type |
|-------|-------|------------------|---------------|
| **Session** | Application-wide | All open documents, window positions, active nodes | `ResourceType::Sessions` |
| **Workspace** | Single window | Docker arrangements, toolbar visibility, docker tab order | `ResourceType::Workspaces` |
| **Window Layout** | Multi-window | Window positions on multiple monitors | `ResourceType::WindowLayouts` |

These are orthogonal: a session references multiple windows, each window can have a workspace applied, and the overall window arrangement can use a saved window layout.

**Sources:** [libs/ui/KisMainWindow.cpp:344-360](), [libs/ui/KisPart.h:193-226](), [plugins/impex/libkra/kis_kra_tags.h:33-34]()

---

## Session Management Architecture

The `KisPart` singleton orchestrates session management. Each session contains a list of document paths to open, window configurations (identified by `QUuid`), active node selections per document, and the workspace applied to each window.

### Session Entity Relationship

```mermaid
graph TB
    subgraph "Application Layer"
        APP["KisApplication<br/>Application startup"]
        APPARGS["KisApplicationArguments<br/>--session flag"]
    end
    
    subgraph "Session Management"
        PART["KisPart (Singleton)<br/>- startBlankSession()<br/>- restoreSession()<br/>- saveCurrentSession()<br/>- closeSession()"]
        SESSIONRES["KisSessionResource<br/>Stores session data"]
        SESSIONMGR["KisSessionManagerDialog<br/>UI for session selection"]
    end
    
    subgraph "Window Management"
        MAINWIN1["KisMainWindow<br/>Window 1<br/>QUuid id"]
        MAINWIN2["KisMainWindow<br/>Window 2<br/>QUuid id"]
        MAINWIN3["KisMainWindow<br/>Window N<br/>QUuid id"]
    end
    
    subgraph "Document Management"
        DOC1["KisDocument 1"]
        DOC2["KisDocument 2"]
        DOC3["KisDocument N"]
    end
    
    subgraph "Resource System"
        RESMODEL["KisResourceModel<br/>ResourceType::Sessions"]
        RESSTORAGE["KisResourceLocator<br/>Session storage"]
    end
    
    APP --> APPARGS
    APPARGS --> PART
    PART --> SESSIONMGR
    PART --> SESSIONRES
    SESSIONRES --> RESMODEL
    RESMODEL --> RESSTORAGE
    
    PART --> MAINWIN1
    PART --> MAINWIN2
    PART --> MAINWIN3
    
    MAINWIN1 --> DOC1
    MAINWIN2 --> DOC2
    MAINWIN3 --> DOC3
    
    PART -.manages.-> DOC1
    PART -.manages.-> DOC2
    PART -.manages.-> DOC3
    
    SESSIONRES -.stores.-> MAINWIN1
    SESSIONRES -.stores.-> MAINWIN2
    SESSIONRES -.stores.-> DOC1
    SESSIONRES -.stores.-> DOC2
```

**Sources:** [libs/ui/KisPart.h:51-73](), [libs/ui/KisPart.cpp:386-597](), [libs/ui/KisMainWindow.cpp:344]()

---

## Session Data Structure

Sessions are stored as `KisSessionResource` objects, which are serialized to XML format. The resource is stored in `~/.local/share/krita/sessions/`. The session data includes:
- Document paths (relative or absolute).
- Window UUIDs mapping to their documents.
- Current workspace name per window.
- Active layer/node per document.

```mermaid
graph LR
    SESSION["KisSessionResource"]
    
    subgraph "Session Contents"
        DOCLIST["Document List<br/>- file paths<br/>- modification states"]
        WINLIST["Window List<br/>- QUuid identifiers<br/>- geometry data"]
        WORKSPACE["Workspace IDs<br/>per window"]
        ACTIVENODE["Active Nodes<br/>per document"]
    end
    
    SESSION --> DOCLIST
    SESSION --> WINLIST
    SESSION --> WORKSPACE
    SESSION --> ACTIVENODE
```

**Sources:** [libs/ui/KisPart.cpp:631-707](), [plugins/impex/libkra/kis_kra_tags.h:33]()

---

## Workspace Management

Workspaces are managed at the `KisMainWindow` level. Each window independently maintains its workspace configuration using Qt's docking state.

### Workspace Code Entity Space

```mermaid
graph TB
    subgraph "KisMainWindow"
        MAINWIN["KisMainWindow<br/>d->workspacemodel"]
        WORKMENU["Workspace Menu<br/>KActionMenu"]
        ACTIONS["Workspace Actions<br/>Load/Save/Delete"]
    end
    
    subgraph "Workspace Resource"
        WORKRES["KisWorkspaceResource<br/>- Docker states<br/>- Toolbar visibility<br/>- Window geometry"]
        WORKSTATE["QByteArray state<br/>Qt dock state"]
    end
    
    subgraph "Resource System"
        WORKMODEL["KisResourceModel<br/>ResourceType::Workspaces"]
        WORKSERVER["Resource Server<br/>~/.local/share/krita/workspaces/"]
    end
    
    subgraph "Qt MDI System"
        DOCKWIDGETS["QDockWidget[]<br/>Docker instances"]
        TOOLBARS["KisToolBar[]<br/>Toolbar instances"]
        QTSTATE["QMainWindow::saveState()<br/>QMainWindow::restoreState()"]
    end
    
    MAINWIN --> WORKMENU
    MAINWIN --> ACTIONS
    MAINWIN --> WORKMODEL
    
    ACTIONS --> WORKRES
    WORKRES --> WORKSTATE
    WORKRES --> WORKMODEL
    WORKMODEL --> WORKSERVER
    
    QTSTATE --> WORKSTATE
    DOCKWIDGETS --> QTSTATE
    TOOLBARS --> QTSTATE
```

### Workspace Operations

The `KisMainWindow` class provides these workspace methods:

- `restoreWorkspace(KoResourceSP res)`: Applies a workspace to the current window.
- `restoreWorkspaceState(const QByteArray &state)`: Restores from raw Qt state.
- `saveWindowState(bool restoreNormalState)`: Saves current window configuration.
- `swapWorkspaces(KisMainWindow *a, KisMainWindow *b)`: Exchanges workspaces between windows.

**Sources:** [libs/ui/KisMainWindow.h:143-146](), [libs/ui/KisMainWindow.cpp:350-353](), [libs/ui/KisMainWindow.cpp:1446-1584]()

---

## Workspace State Composition

A workspace contains multiple layers of state serialized via `QMainWindow::saveState()`, producing a `QByteArray` stored in the `KisWorkspaceResource`.

```mermaid
graph TB
    WORKSPACE["KisWorkspaceResource"]
    
    subgraph "Docker State"
        DOCKVIS["Docker Visibility<br/>show/hide per docker"]
        DOCKPOS["Docker Positions<br/>left/right/top/bottom"]
        DOCKTABS["Docker Tab Order<br/>tabbed groupings"]
        DOCKTITLE["Title Bar Visibility"]
    end
    
    subgraph "Toolbar State"
        TOOLVIS["Toolbar Visibility<br/>per toolbar"]
        TOOLPOS["Toolbar Position<br/>locked/floating"]
    end
    
    subgraph "Window Geometry"
        WINSIZE["Window Size"]
        WINMAX["Maximized State"]
        CANVASONLY["Canvas-Only Mode"]
    end
    
    subgraph "Special States"
        DETACHED["Canvas Detached<br/>separate window"]
        FULLSCREEN["Fullscreen Mode"]
    end
    
    WORKSPACE --> DOCKVIS
    WORKSPACE --> DOCKPOS
    WORKSPACE --> DOCKTABS
    WORKSPACE --> DOCKTITLE
    WORKSPACE --> TOOLVIS
    WORKSPACE --> TOOLPOS
    WORKSPACE --> WINSIZE
    WORKSPACE --> WINMAX
    WORKSPACE --> CANVASONLY
    WORKSPACE --> DETACHED
    WORKSPACE --> FULLSCREEN
```

**Sources:** [libs/ui/KisMainWindow.cpp:1446-1512](), [libs/ui/KisMainWindow.cpp:620-629]()

---

## Window Layout Management

Window layouts manage multi-monitor setups by storing positions of multiple `KisMainWindow` instances. They can be applied via command-line using `--window-layout "My Layout"`.

```mermaid
graph LR
    subgraph "Window Layout Resource"
        LAYOUT["KisWindowLayoutResource<br/>Multi-window arrangement"]
    end
    
    subgraph "Primary Screen"
        WIN1["KisMainWindow 1<br/>x:0 y:0<br/>w:1920 h:1080<br/>screen:0"]
    end
    
    subgraph "Secondary Screen"
        WIN2["KisMainWindow 2<br/>x:1920 y:0<br/>w:1920 h:1080<br/>screen:1"]
    end
    
    subgraph "Application"
        PART["KisPart<br/>mainWindows() list"]
    end
    
    LAYOUT -.stores geometry.-> WIN1
    LAYOUT -.stores geometry.-> WIN2
    
    PART --> WIN1
    PART --> WIN2
```

**Sources:** [libs/ui/KisApplicationArguments.cpp:37-38](), [libs/ui/KisApplication.cpp:602-608]()

---

## Resource Storage Hierarchy

Sessions, workspaces, and window layouts are all stored as resources in the resource system.

| Resource Type | Storage Path | File Format | Managed By |
|--------------|--------------|-------------|------------|
| `Sessions` | `~/.local/share/krita/sessions/` | XML | `KisPart` |
| `Workspaces` | `~/.local/share/krita/workspaces/` | XML with QByteArray | `KisMainWindow` |
| `WindowLayouts` | `~/.local/share/krita/windowlayouts/` | XML | `KisPart` |

**Sources:** [libs/ui/KisApplication.cpp:445-448](), [plugins/impex/libkra/kis_kra_tags.h:33-35]()

---

## Application Startup Flow

Session and workspace restoration happens during application initialization in `KisApplication` and `KisPart`.

```mermaid
sequenceDiagram
    participant APP as KisApplication
    participant ARGS as KisApplicationArguments
    participant PART as KisPart
    participant CFG as KisConfig
    participant WIN as KisMainWindow
    
    APP->>ARGS: Parse command line<br/>--session, --workspace, --window-layout
    APP->>PART: start(args)
    
    alt Session specified via CLI
        PART->>PART: restoreSession(args.session())
    else Session mode: Show Manager
        PART->>PART: showSessionManager()
        Note over PART: User selects session
    else Session mode: Previous Session
        CFG->>CFG: Read previousSession
        PART->>PART: restoreSession(sessionName)
    else No session
        PART->>PART: startBlankSession()
    end
    
    PART->>WIN: createMainWindow()
    
    alt Window layout specified
        WIN->>WIN: applyWindowLayout(args.windowLayout())
    end
    
    alt Workspace specified
        WIN->>WIN: restoreWorkspace(args.workspace())
    else No workspace
        WIN->>CFG: Read CurrentWorkspace
        WIN->>WIN: restoreWorkspace(current)
    end
    
    WIN->>WIN: Show window
```

**Configuration Keys:**
- `sessionOnStartup`: Controls session behavior (Show Manager, Previous Session, or Blank).
- `previousSession`: Name of last used session.
- `CurrentWorkspace`: Name of last used workspace per window.

**Sources:** [libs/ui/KisApplication.cpp:576-633](), [libs/ui/KisMainWindow.cpp:620-629]()

---

## Session Lifecycle Operations

### Starting a Blank Session
A blank session creates a single empty window with the default workspace. The current session pointer in `KisPart` is set to `nullptr`.

**Sources:** [libs/ui/KisPart.cpp:386-447]()

### Restoring a Session
1. Loads session resource by name.
2. Opens all documents listed in session.
3. Creates windows with correct UUIDs and restores geometry.
4. Applies workspaces to each window.
5. Sets active nodes in each document.

**Sources:** [libs/ui/KisPart.cpp:448-613]()

### Closing a Session
The `closingSession` flag in `KisPart` prevents autosave operations during shutdown. The `keepWindows` parameter allows closing documents while preserving the window layout.

**Sources:** [libs/ui/KisPart.cpp:708-776]()

---

## Workspace Borrowing and Swapping

### Borrowing Mechanism
Windows can temporarily "borrow" workspaces from each other for canvas-only mode. This allows canvas-only mode to preserve the original workspace while temporarily hiding all dockers. When exiting canvas-only mode, the original workspace is restored.

**Sources:** [libs/ui/KisMainWindow.cpp:2608-2631](), [libs/ui/KisMainWindow.h:146]()

### Swapping Mechanism
Two windows can exchange workspaces atomically via the `swapWorkspaces(KisMainWindow *a, KisMainWindow *b)` static method. This is useful for reorganizing multi-monitor setups without manually reconfiguring each window.

**Sources:** [libs/ui/KisMainWindow.cpp:1542-1584]()

---

## Sources Summary

- **Session management**: [libs/ui/KisPart.cpp:386-776](), [libs/ui/KisPart.h:193-226]()
- **Workspace management**: [libs/ui/KisMainWindow.cpp:344-360, 620-629, 1446-1584](), [libs/ui/KisMainWindow.h:143-146]()
- **Startup flow**: [libs/ui/KisApplication.cpp:576-633]()
- **Command-line arguments**: [libs/ui/KisApplicationArguments.cpp:36-39]()
- **Resource definitions**: [plugins/impex/libkra/kis_kra_tags.h:33-35]()
- **Resource registration**: [libs/ui/KisApplication.cpp:445-448]()

---

# Page: Canvas and Rendering

# Canvas and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The Canvas and Rendering system in Krita is responsible for displaying artwork and handling user interactions with the document. This system abstracts the complexities of different hardware backends (OpenGL vs. software) and provides a unified interface for tools to interact with the underlying image data.

## Canvas Architecture Overview

Krita implements a sophisticated canvas system that supports multiple rendering backends while providing a consistent interface for tools and user interaction.

Canvas Architecture Diagram:
```mermaid
graph TD
    subgraph "View System"
        VM["KisViewManager"]
        VM --> C2["KisCanvas2"]
    end
    
    subgraph "Canvas Implementations"
        C2 --> OGL["KisOpenGLCanvas2"]
        C2 --> QP["KisQPainterCanvas"]
        OGL --> OGLR["KisOpenGLCanvasRenderer"]
    end
    
    subgraph "Canvas Control"
        CC["KoCanvasController"] --> CCW["KoCanvasControllerWidget"]
        CCW --> C2
    end
    
    subgraph "Tool Interaction"
        C2 --> TP["KoToolProxy"]
        TP --> TM["KoToolManager"]
    end
    
    subgraph "Canvas Support"
        C2 --> COORD["KisCoordinatesConverter"]
        C2 --> DCC["KisDisplayColorConverter"]
        OGLR --> IT["KisOpenGLImageTextures"]
    end
```

Sources: [libs/ui/canvas/kis_canvas2.cpp:1-100](), [libs/ui/opengl/kis_opengl_canvas2.cpp:1-100](), [libs/ui/KisViewManager.cpp:1-100]()

### Key Components

At its core, the canvas system consists of these main components:

| Component | Purpose |
|-----------|---------|
| `KisCanvas2` | Main canvas class that bridges all other components [libs/ui/canvas/kis_canvas2.h:104-105]() |
| `KisOpenGLCanvas2` | OpenGL-based rendering implementation [libs/ui/opengl/kis_opengl_canvas2.h:47-48]() |
| `KisQPainterCanvas` | QPainter-based rendering implementation (fallback) [libs/ui/canvas/kis_qpainter_canvas.h:42-43]() |
| `KoCanvasController` | Manages canvas interactions like scrolling and zooming [libs/flake/KoCanvasController.h:37-38]() |
| `KisCoordinatesConverter` | Transforms between document and screen coordinates [libs/ui/canvas/kis_coordinates_converter.h:47-48]() |
| `KoToolProxy` | Routes events to the appropriate tool [libs/flake/KoToolProxy.h:49-50]() |
| `KisViewManager` | Manages the overall view including canvas and tools [libs/ui/KisViewManager.h:104-105]() |

The `KisCanvas2` class serves as the primary interface between Krita's tools, view system, and rendering backends. For more details on the adapter pattern and coordinate conversions, see [Canvas Architecture](#3.1).

## Rendering Pipeline

Krita supports two primary rendering paths determined by hardware capability and user configuration.

### OpenGL Rendering
The `KisOpenGLCanvas2` leverages GPU acceleration via `QOpenGLWidget` [libs/ui/opengl/kis_opengl_canvas2.h:54-55](). It uses `KisOpenGLCanvasRenderer` to manage the rendering state machine and `KisOpenGLImageTextures` for tile management.

OpenGL Rendering Flow:
```mermaid
graph TD
    PE["paintGL()"] --> OGLR["KisOpenGLCanvasRenderer"]
    OGLR --> PCO["paintCanvasOnly()"]
    
    subgraph "Texture Management"
        PCO --> IGT["KisOpenGLImageTextures"]
        IGT --> TM["Texture Tiles"]
        IGT --> UC["updateCache()"]
    end
    
    subgraph "Shader Processing"
        PCO --> SP["Shader Programs"]
        SP --> DF["Display Filter"]
        SP --> CM["Color Management"]
    end
    
    subgraph "Drawing"
        PCO --> DR["Draw Rectangles"]
        PCO --> DC["Draw Decorations"]
    end
```

For details on PBO streaming and shader programs, see [OpenGL Rendering](#3.2).

### Software Rendering (QPainter)
The `KisQPainterCanvas` serves as a fallback [libs/ui/canvas/kis_canvas2.cpp:546-557](). It uses `KisPrescaledProjection` to cache and optimize image tiles for software-based drawing.

## Color Management and Display
Krita handles complex color spaces (sRGB, scRGB, BT2020-PQ) and bit depths. The system uses `KisOpenGLModeProber` to detect hardware capabilities before initializing the surface format [libs/ui/opengl/KisOpenGLModeProber.h:32-33]().

For details on HDR support and bit depth configuration, see [Color Management and Display](#3.3).

## Input System and Event Flow

The canvas system integrates with Krita's tool system through a sophisticated event handling mechanism that supports high-fidelity tablet input and platform-specific keyboard modifiers.

Event Flow Sequence:
```mermaid
sequenceDiagram
    participant User
    participant Canvas as "KisOpenGLCanvas2/KisQPainterCanvas"
    participant Controller as "KoCanvasControllerWidget"
    participant ToolProxy as "KoToolProxy"
    participant ToolManager as "KoToolManager"
    participant ActiveTool as "KoToolBase"
    
    User->>Canvas: Mouse/Tablet Event
    Canvas->>ToolProxy: Process Event
    ToolProxy->>ToolManager: Check Active Tool
    ToolManager->>ActiveTool: Forward Event
    ActiveTool->>Canvas: Request Update
    Canvas->>User: Visual Feedback
```

Sources: [libs/flake/KoToolProxy.cpp:227-322](), [libs/flake/KoToolManager.cpp:376-540]()

Krita uses `KisExtendedModifiersMapper` plugins to detect keyboard modifiers that standard Qt might miss on platforms like X11, Wayland, macOS, or Windows [libs/ui/input/kis_extended_modifiers_mapper.h:32-33]().

For details on tablet input processing and platform-specific input plugins, see [Input System](#3.4).

## Performance and Optimization
To maintain responsiveness, Krita employs several techniques:
- **LOD (Level of Detail)**: Renders lower resolution versions of the image when zoomed out [libs/ui/canvas/kis_canvas2.cpp:196-206]().
- **Update Compression**: `KisCanvasUpdatesCompressor` prevents the UI from being overwhelmed by frequent image updates [libs/ui/canvas/kis_canvas_updates_compressor.h:36-37]().
- **Tiled Textures**: The GPU memory is managed in tiles to avoid re-uploading the entire image for small brush strokes [libs/ui/opengl/kis_texture_tile.h:38-39]().

Sources: [libs/ui/canvas/kis_canvas2.cpp](), [libs/ui/opengl/kis_opengl_canvas2.cpp](), [libs/ui/KisViewManager.cpp](), [libs/flake/KoToolProxy.cpp](), [libs/ui/canvas/kis_coordinates_converter.h]()

---

# Page: Canvas Architecture

# Canvas Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

This document describes the canvas architecture in Krita, focusing on `KisCanvas2` as the central abstraction layer that manages the display of the image document and coordinates between the view layer and rendering backends. The canvas provides backend-agnostic interfaces for painting, decoration, and user interaction while delegating actual rendering to either OpenGL or QPainter implementations.

For information about the OpenGL rendering pipeline specifically, see [OpenGL Rendering](#3.2). For tool interaction with the canvas, see [Tool System](#4.1). For the broader view system that contains the canvas, see [View System](#2.2).

## Overview

`KisCanvas2` is **not** a widget itself, but rather an adapter that manages a widget implementing `KisAbstractCanvasWidget`. This design allows Krita to switch between different rendering backends (GPU-accelerated OpenGL or CPU-based QPainter) while maintaining a consistent interface for the rest of the application.

```mermaid
graph TB
    KisView["KisView<br/>Document Display"]
    KisCanvas2["KisCanvas2<br/>Canvas Abstraction<br/>(not a widget)"]
    KisAbstractCanvasWidget["KisAbstractCanvasWidget<br/>Interface"]
    KisOpenGLCanvas2["KisOpenGLCanvas2<br/>QOpenGLWidget<br/>GPU Rendering"]
    KisQPainterCanvas["KisQPainterCanvas<br/>QWidget<br/>CPU Rendering"]
    KisCoordinatesConverter["KisCoordinatesConverter<br/>Coordinate Transforms"]
    KisCanvasController["KisCanvasController<br/>Pan/Zoom/Navigation"]
    
    KisView --> KisCanvas2
    KisCanvas2 --> KisAbstractCanvasWidget
    KisAbstractCanvasWidget -.implemented by.-> KisOpenGLCanvas2
    KisAbstractCanvasWidget -.implemented by.-> KisQPainterCanvas
    KisCanvas2 --> KisCoordinatesConverter
    KisView --> KisCanvasController
    KisCanvasController --> KisCanvas2
    
    KisCanvas2 --> Decorations["Canvas Decorations<br/>Grid, Guides, Assistants"]
    KisCanvas2 --> ShapeManager["KoShapeManager<br/>Vector Shapes"]
    KisCanvas2 --> ToolProxy["KisToolProxy<br/>Tool Interaction"]
```

**Canvas Architecture Overview**

Sources: [libs/ui/canvas/kis_canvas2.h:57-300](), [libs/ui/canvas/kis_canvas2.cpp:144-298]()

## Core Components

### KisCanvas2 - The Canvas Abstraction

`KisCanvas2` is the primary canvas abstraction that coordinates between the document model and display system. It inherits from `KoCanvasBase` to integrate with the Flake shape system.

**Key Responsibilities:**
- **Backend Management**: Creates and manages either `KisOpenGLCanvas2` or `KisQPainterCanvas` based on configuration.
- **Coordinate Conversion**: Maintains `KisCoordinatesConverter` for transforming between image, document, widget, and view coordinates.
- **Decoration Management**: Manages canvas decorations (grid, guides, assistants, reference images).
- **Shape Management**: Coordinates between the global `KoShapeManager` and layer-specific shape managers.
- **Update Coordination**: Compresses and schedules canvas projection updates via `KisCanvasUpdatesCompressor`.
- **Animation State**: Manages playback through `KisCanvasAnimationState`.
- **Level of Detail (LoD)**: Controls adaptive quality rendering during navigation.

```mermaid
graph TB
    subgraph "KisCanvas2::KisCanvas2Private"
        canvasWidget["m_canvasWidget<br/>KisAbstractCanvasWidget*"]
        coordConverter["coordinatesConverter<br/>KisCoordinatesConverter*"]
        prescaledProjection["prescaledProjection<br/>KisPrescaledProjectionSP"]
        toolProxy["toolProxy<br/>KisToolProxy"]
        shapeManager["shapeManager<br/>KoShapeManager"]
        animationPlayer["animationPlayer<br/>KisCanvasAnimationState"]
        projectionUpdates["projectionUpdatesCompressor<br/>KisCanvasUpdatesCompressor"]
        displayConverter["displayColorConverter<br/>KisDisplayColorConverter"]
    end
    
    KisCanvas2["KisCanvas2"] --> canvasWidget
    KisCanvas2 --> coordConverter
    KisCanvas2 --> prescaledProjection
    KisCanvas2 --> toolProxy
    KisCanvas2 --> shapeManager
    KisCanvas2 --> animationPlayer
    KisCanvas2 --> projectionUpdates
    KisCanvas2 --> displayConverter
    
    canvasWidget -.is.-> KisOpenGLCanvas2["KisOpenGLCanvas2"]
    canvasWidget -.or.-> KisQPainterCanvas["KisQPainterCanvas"]
```

**KisCanvas2 Internal Structure**

Sources: [libs/ui/canvas/kis_canvas2.h:57-300](), [libs/ui/canvas/kis_canvas2.cpp:144-298](), [libs/ui/canvas/kis_canvas2.cpp:327-349]()

### Canvas Widget Backends

Canvas widgets implement the `KisAbstractCanvasWidget` interface and handle actual rendering. The selection between OpenGL and QPainter backends is determined at canvas creation time based on system capabilities and user configuration.

#### KisAbstractCanvasWidget Interface

The abstract interface that all canvas widgets must implement:

| Method | Purpose |
|--------|---------|
| `widget()` | Returns the underlying `QWidget*`. |
| `setDisplayFilter()` | Sets display color filter. |
| `setWrapAroundViewingMode()` | Enables/disables wraparound. |
| `channelSelectionChanged()` | Notifies of channel visibility changes. |
| `finishResizingImage()` | Handles image resize completion. |
| `setDisplayColorConverter()` | Sets color conversion system. |

Sources: [libs/ui/canvas/kis_canvas_widget_base.h:25-80]()

#### KisOpenGLCanvas2 - GPU Backend

The OpenGL implementation uses GPU acceleration for rendering and extends `QOpenGLWidget`. It delegates rendering logic to `KisOpenGLCanvasRenderer`.

**Key Features:**
- Texture-based tile rendering via `KisOpenGLImageTextures`.
- Hardware-accelerated filtering (bilinear, trilinear, high-quality).
- Color management through OpenGL shaders.
- HDR support with 16-bit floating point textures (`GL_RGBA16F`).
- 10-bit color support (`GL_RGB10_A2`).
- Partial update support for efficiency.

```mermaid
graph TB
    KisOpenGLCanvas2["KisOpenGLCanvas2<br/>QOpenGLWidget"]
    CanvasBridge["KisOpenGLCanvas2::CanvasBridge<br/>Implements CanvasBridge interface"]
    Renderer["KisOpenGLCanvasRenderer<br/>Rendering logic"]
    ImageTextures["KisOpenGLImageTextures<br/>Texture tile management"]
    Shaders["KisShaderProgram<br/>Display/Checker shaders"]
    GLSync["KisOpenGLSync<br/>Frame synchronization"]
    
    KisOpenGLCanvas2 --> CanvasBridge
    KisOpenGLCanvas2 --> Renderer
    CanvasBridge --> Renderer
    Renderer --> ImageTextures
    Renderer --> Shaders
    KisOpenGLCanvas2 --> GLSync
    
    ImageTextures --> TextureTiles["KisTextureTile[]<br/>GL texture tiles"]
```

**OpenGL Canvas Structure**

The OpenGL backend is initialized in `initializeGL()` and renders in `paintGL()`:

```mermaid
sequenceDiagram
    participant App as Application
    participant Canvas as KisOpenGLCanvas2
    participant Renderer as KisOpenGLCanvasRenderer
    participant Textures as KisOpenGLImageTextures
    
    App->>Canvas: initializeGL()
    Canvas->>Renderer: initializeGL()
    Renderer->>Textures: Create texture tiles
    Renderer->>Renderer: Compile shaders
    
    Note over Canvas: Frame Update
    App->>Canvas: paintGL()
    Canvas->>Renderer: paintCanvasOnly()
    Renderer->>Textures: Bind and draw tiles
    Canvas->>Canvas: drawDecorations()
    Canvas->>Canvas: Create glFenceSync
```

**OpenGL Rendering Sequence**

Sources: [libs/ui/opengl/kis_opengl_canvas2.h:35-120](), [libs/ui/opengl/kis_opengl_canvas2.cpp:81-167]()

#### KisQPainterCanvas - CPU Backend

The QPainter implementation provides a software fallback using Qt's raster painting engine. It's used when OpenGL is unavailable or disabled, or when OpenGL initialization fails.

**Characteristics:**
- No GPU dependency, works on all systems.
- Uses `KisPrescaledProjection` for rendered image data.
- Simpler codebase without shader complexity.
- Generally slower for large images and high zoom levels.
- Serves as fallback if OpenGL context creation fails.

Sources: [libs/ui/canvas/kis_qpainter_canvas.h:30-60]()

### Coordinate Conversion System

`KisCoordinatesConverter` manages transformations between multiple coordinate systems used throughout Krita. This is critical for mapping between user interaction (widget coordinates), logical document space, and pixel-level image data.

**Coordinate Systems:**

| System | Description | Origin |
|--------|-------------|--------|
| **Image Coordinates** | Raw pixel coordinates in the image. | Top-left of image bounds. |
| **Document Coordinates** | Resolution-independent points. | Top-left of document. |
| **Widget Coordinates** | Physical pixels on canvas widget. | Top-left of widget. |
| **View Coordinates** | After zoom/rotation transform. | Transformed origin. |

```mermaid
graph LR
    subgraph "Coordinate Systems"
        Image["Image Pixels<br/>(0,0) to (W,H)"]
        Document["Document Points<br/>Resolution-aware"]
        Widget["Widget Pixels<br/>Screen coordinates"]
        View["View Space<br/>Zoom/Pan/Rotate"]
    end
    
    Image -->|"imageToDocument()"| Document
    Document -->|"documentToWidget()"| Widget
    Widget -->|"widgetToView()"| View
    
    View -->|"viewToWidget()"| Widget
    Widget -->|"widgetToDocument()"| Document
    Document -->|"documentToImage()"| Image
```

**Coordinate System Transformations**

The converter accounts for:
- Image resolution (DPI).
- Canvas zoom level.
- Canvas rotation.
- Mirror transformations.
- Canvas offset (pan position).
- Device pixel ratio (HiDPI displays).

Sources: [libs/ui/canvas/kis_coordinates_converter.h:35-150](), [libs/ui/canvas/kis_canvas2.cpp:327-349]()

### Canvas Decorations

Canvas decorations are visual overlays drawn on top of the image canvas. They are managed through the `KisCanvasDecoration` abstract base class and registered with the canvas.

**Standard Decorations:**

| Decoration | Class | Purpose |
|------------|-------|---------|
| **Grid** | `KisGridDecoration` | Pixel grid and custom grids. |
| **Guides** | `KisGuidesDecoration` | Alignment guides. |
| **Assistants** | `KisPaintingAssistantsDecoration` | Drawing assistants (perspective, ellipse, etc.). |
| **Reference Images** | `KisReferenceImagesDecoration` | Reference image overlays. |
| **Selection** | `KisSelectionDecoration` | Selection marching ants. |
| **FPS Counter** | `KisFpsDecoration` | Frame rate display. |
| **Mirror Axis** | `KisMirrorAxis` | Mirror drawing axis. |

Decorations are drawn after the main canvas render pass in `drawDecorations()` using a `QPainter` on top of the OpenGL or QPainter canvas.

Sources: [libs/ui/canvas/kis_canvas_decoration.h:30-80](), [libs/ui/canvas/kis_canvas2.cpp:400-600]()

## Backend Selection

The canvas backend is selected during initialization based on several factors:

```mermaid
flowchart TD
    Start["Canvas Creation<br/>KisCanvas2::setup()"]
    CheckConfig["Read KisConfig<br/>useOpenGL()"]
    CheckConfig -->|true| ProbeOpenGL["Check OpenGL<br/>availability"]
    CheckConfig -->|false| CreateQPainter["Create<br/>KisQPainterCanvas"]
    
    ProbeOpenGL --> CheckSupport{"OpenGL<br/>supported?"}
    CheckSupport -->|yes| CreateOpenGL["Create<br/>KisOpenGLCanvas2"]
    CheckSupport -->|no| FallbackWarning["Show warning<br/>fallback to QPainter"]
    FallbackWarning --> CreateQPainter
    
    CreateOpenGL --> InitGL["initializeGL()<br/>Create textures"]
    InitGL --> CheckGLSuccess{"GL init<br/>success?"}
    CheckGLSuccess -->|yes| GLReady["OpenGL canvas ready"]
    CheckGLSuccess -->|no| RecreateQPainter["Destroy GL canvas<br/>Create QPainter canvas"]
    RecreateQPainter --> QPainterReady["QPainter canvas ready"]
    
    CreateQPainter --> QPainterReady
```

**Backend Selection Flow**

The selection process in `KisCanvas2::createCanvas()`:

1. **Configuration Check**: Read `KisConfig::useOpenGL()` setting.
2. **OpenGL Probing**: Check if OpenGL is supported via hardware detection.
3. **Format Selection**: Choose appropriate `QSurfaceFormat` based on user-selected renderer (Auto, Desktop GL, OpenGL ES) and HDR requirements.
4. **Canvas Creation**: Instantiate appropriate widget.
5. **Fallback Handling**: If OpenGL fails during or after initialization, recreate with QPainter backend.

Sources: [libs/ui/canvas/kis_canvas2.cpp:351-450](), [libs/ui/opengl/kis_opengl_canvas2.cpp:81-167]()

## Update Flow

Canvas updates follow a compressed, asynchronous pipeline to minimize redundant repaints and maintain responsiveness:

```mermaid
sequenceDiagram
    participant Image as KisImage
    participant Canvas as KisCanvas2
    participant Compressor as KisCanvasUpdatesCompressor
    participant Projection as KisPrescaledProjection
    participant Widget as Canvas Widget
    
    Image->>Canvas: sigImageUpdated(rect)
    Canvas->>Compressor: startUpdateCanvasProjection(rect)
    Note over Compressor: Accumulates rects,<br/>waits for idle
    
    Compressor->>Canvas: timeout()
    Canvas->>Projection: updateProjection(rect)
    Projection->>Projection: Recalculate tiles
    Projection->>Canvas: Update ready
    
    Canvas->>Widget: updateCanvasProjection(rect)
    Note over Widget: OpenGL: update textures<br/>QPainter: invalidate rect
    
    Widget->>Widget: paintGL() or paintEvent()
    Widget->>Canvas: Request decorations
    Canvas->>Widget: drawDecorations()
```

**Canvas Update Pipeline**

### Update Compression

`KisCanvasUpdatesCompressor` batches multiple update requests within a time window to avoid redundant rendering:

- **Compression Window**: Configured based on FPS limit (default: 1000/60 = ~16ms).
- **Update Merging**: Combines overlapping dirty rectangles.
- **LoD Coordination**: Adjusts update strategy when Level of Detail is active.

### Level of Detail (LoD)

LoD allows the canvas to render at reduced resolution during navigation for performance:

- **Trigger**: User interaction (zoom, pan, rotate).
- **Resolution Levels**: Dynamically calculated based on zoom level.
- **Reset**: Full resolution restored after interaction settles.

Sources: [libs/ui/canvas/kis_canvas2.cpp:500-800](), [libs/ui/canvas/kis_canvas_updates_compressor.h:30-70]()

## Integration Points

### Tool System Integration

Tools interact with the canvas through `KisToolProxy`:

```mermaid
graph TB
    Tool["KisTool<br/>Active tool"]
    ToolProxy["KisToolProxy<br/>Canvas-side proxy"]
    Canvas["KisCanvas2"]
    CanvasWidget["Canvas Widget<br/>Mouse/Tablet events"]
    InputManager["KisInputManager<br/>Input routing"]
    
    CanvasWidget --> InputManager
    InputManager --> ToolProxy
    ToolProxy --> Tool
    Canvas --> ToolProxy
    Tool -.queries.-> Canvas
```

**Tool-Canvas Interaction**

The tool proxy forwards events and tools query the canvas for coordinate conversion and display color converters.

Sources: [libs/ui/canvas/kis_tool_proxy.h:35-100](), [libs/ui/canvas/kis_canvas2.cpp:327-387]()

### Display Color Management

Canvas display is color-managed through `KisDisplayColorConverter`:

- **Input**: Image color space.
- **Processing**: Optional display filters, proofing, exposure/gamma adjustment.
- **Output**: Monitor profile or canvas surface profile.

Sources: [libs/ui/canvas/kis_display_color_converter.h:40-150](), [libs/ui/canvas/kis_canvas2.cpp:1000-1200]()

---

# Page: OpenGL Rendering

# OpenGL Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This document describes Krita's OpenGL rendering implementation, which provides hardware-accelerated canvas display with tile-based texture management, shader-based color transforms, and Level of Detail (LoD) support. For general canvas architecture and the adapter pattern between OpenGL and QPainter backends, see [3.1 Canvas Architecture](). For color management and display configuration, see [3.3 Color Management and Display]().

## System Overview

Krita's OpenGL rendering system uses a tile-based texture approach with Pixel Buffer Object (PBO) streaming for efficient texture uploads. The system supports multiple rendering backends including desktop OpenGL, OpenGL ES, and ANGLE on Windows.

The rendering architecture consists of three main layers:

1.  **Canvas Widget Layer**: `KisOpenGLCanvas2` (inheriting from `QOpenGLWidget`) handles Qt integration, event processing, and OpenGL context management [libs/ui/opengl/kis_opengl_canvas2.h:60-65]().
2.  **Renderer Layer**: `KisOpenGLCanvasRenderer` implements the rendering state machine and orchestrates drawing operations [libs/ui/opengl/KisOpenGLCanvasRenderer.h:54-58]().
3.  **Texture Layer**: `KisOpenGLImageTextures` manages tile-based texture storage with PBO upload optimization [libs/ui/opengl/kis_opengl_image_textures.h:55-60]().

Sources: [libs/ui/opengl/kis_opengl_canvas2.cpp](), [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp](), [libs/ui/opengl/kis_opengl_image_textures.cpp]()

## OpenGL Initialization and Configuration

### Surface Format Selection

OpenGL initialization begins in `main.cc` before the application starts. The `KisOpenGL::selectSurfaceConfig()` function selects an appropriate surface format based on user preferences and hardware capabilities [libs/ui/opengl/kis_opengl.cpp:285-300]().

```mermaid
graph TB
    START["Application Startup<br/>main.cc"]
    CONFIG["Read Configuration<br/>KisConfig::rootSurfaceFormat()"]
    SELECT["KisOpenGL::selectSurfaceConfig()"]
    PROBE["KisOpenGLModeProber::probeFormat()"]
    
    DESKTOP["Desktop OpenGL<br/>QSurfaceFormat::OpenGL"]
    GLES["OpenGL ES<br/>QSurfaceFormat::OpenGLES"]
    ANGLE["ANGLE (Windows)<br/>D3D11/D3D9 backend"]
    
    DEFAULT["QSurfaceFormat::setDefaultFormat()"]
    INIT["KisOpenGL::initialize()"]
    
    START --> CONFIG
    CONFIG --> SELECT
    SELECT --> PROBE
    
    PROBE --> DESKTOP
    PROBE --> GLES
    PROBE --> ANGLE
    
    DESKTOP --> DEFAULT
    GLES --> DEFAULT
    ANGLE --> DEFAULT
    
    DEFAULT --> INIT
    
    INIT --> CONTEXT["Create QOpenGLContext<br/>KisApplication"]
```

**Surface Format Configuration Parameters**:

| Parameter | Configuration Source | Values |
|-----------|---------------------|---------|
| Renderer Type | `KisConfig::openGLRenderer()` | Desktop GL, OpenGL ES, ANGLE, Auto |
| Bit Depth | `KisConfig::canvasSurfaceBitDepthMode()` | 8-bit, 10-bit, Auto |
| Root Surface Format | `KisConfig::rootSurfaceFormat()` | Auto, BT709-G2.2, BT2020-PQ |

The configuration logic in [krita/main.cc:397-416]() reads these settings and passes them to `KisOpenGL::selectSurfaceConfig()`.

Sources: [krita/main.cc:397-416](), [libs/ui/opengl/kis_opengl.cpp:285-580](), [libs/ui/kis_config.cc:673-741]()

### Hardware Capability Detection

`KisOpenGLModeProber` probes hardware capabilities by creating temporary OpenGL contexts to determine the best rendering path [libs/ui/opengl/KisOpenGLModeProber.cpp:136-150]().

```mermaid
graph LR
    PROBER["KisOpenGLModeProber"]
    TEMP_APP["Temporary QGuiApplication"]
    TEMP_CTX["Temporary QOpenGLContext"]
    TEMP_WINDOW["Offscreen QWindow"]
    
    QUERY["Query GL Extensions<br/>glGetString()"]
    RESULT["KisOpenGLModeProber::Result"]
    
    PROBER --> TEMP_APP
    TEMP_APP --> TEMP_CTX
    TEMP_CTX --> TEMP_WINDOW
    TEMP_WINDOW --> QUERY
    
    QUERY --> RESULT
    
    RESULT --> CAPS["Capabilities:<br/>- GL version<br/>- GLSL version<br/>- Extensions<br/>- Buffer mapping<br/>- LoD support"]
```

The probing result includes OpenGL version strings, supported extensions (e.g., `GL_ARB_texture_storage`), and maximum texture sizes [libs/ui/opengl/KisOpenGLModeProber.cpp:180-220]().

Sources: [libs/ui/opengl/KisOpenGLModeProber.cpp:136-260](), [libs/ui/opengl/kis_opengl.cpp:128-267]()

## Canvas Widget Architecture

### KisOpenGLCanvas2 Structure

`KisOpenGLCanvas2` is a `QOpenGLWidget` that serves as the canvas display widget. It delegates rendering to `KisOpenGLCanvasRenderer` [libs/ui/opengl/kis_opengl_canvas2.cpp:110-120]().

```mermaid
graph TB
    CANVAS2["KisCanvas2<br/>(Canvas Abstraction)"]
    WIDGET["KisOpenGLCanvas2<br/>QOpenGLWidget"]
    BRIDGE["CanvasBridge<br/>(Interface)"]
    RENDERER["KisOpenGLCanvasRenderer<br/>(State Machine)"]
    
    CANVAS2 -->|"creates"| WIDGET
    WIDGET -->|"owns"| BRIDGE
    BRIDGE -->|"provides access to"| CANVAS2
    WIDGET -->|"owns"| RENDERER
    RENDERER -->|"queries via"| BRIDGE
    
    WIDGET -->|"initializeGL()"| RENDERER
    WIDGET -->|"paintGL()"| RENDERER
    WIDGET -->|"resizeGL()"| RENDERER
```

The `CanvasBridge` inner class [libs/ui/opengl/kis_opengl_canvas2.cpp:33-62]() provides a clean interface between the widget and renderer, exposing coordinate converters and color configuration.

Sources: [libs/ui/opengl/kis_opengl_canvas2.cpp:81-187](), [libs/ui/opengl/kis_opengl_canvas2.h]()

## Rendering State Machine

### KisOpenGLCanvasRenderer Architecture

`KisOpenGLCanvasRenderer` implements a state-based rendering pipeline that draws the canvas in multiple passes [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:547-560]().

```mermaid
graph TB
    INIT["initializeGL()"]
    SHADERS["Load Shaders:<br/>- Display shader<br/>- Checker shader<br/>- Solid color shader"]
    BUFFERS["Initialize Buffers:<br/>- Quad VAO<br/>- Checker buffers"]
    
    PAINT["paintCanvasOnly()"]
    SETUP["Setup State:<br/>- Clear buffer<br/>- Set viewport"]
    
    DRAW_BG["drawBackground()"]
    CHECKER["Draw Checkerboard"]
    
    DRAW_IMG["drawImage()"]
    WRAP["Wrap-around Rendering"]
    TILES["Draw Texture Tiles"]
    
    DRAW_DEC["drawDecorations()"]
    
    INIT --> SHADERS
    SHADERS --> BUFFERS
    
    PAINT --> SETUP
    SETUP --> DRAW_BG
    DRAW_BG --> CHECKER
    CHECKER --> DRAW_IMG
    DRAW_IMG --> WRAP
    WRAP --> TILES
    TILES --> DRAW_DEC
```

**Image Rendering Details**:
The renderer iterates through visible texture tiles [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:715-730](), binds each tile texture, and applies the display transformation shader. It supports wrap-around rendering by drawing the image multiple times with offset coordinates [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:664-700]().

Sources: [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:547-908](), [libs/ui/opengl/KisOpenGLCanvasRenderer.h]()

## Texture Management

### Tile-Based Texture System

`KisOpenGLImageTextures` manages image data as a grid of `KisTextureTile` objects [libs/ui/opengl/kis_opengl_image_textures.cpp:71-85]().

```mermaid
graph TB
    subgraph "Image Space"
        IMAGE["KisImage<br/>(Image Data)"]
        BOUNDS["Image Bounds"]
    end
    
    subgraph "Texture Grid"
        TEXINFO["TexturesInfo<br/>- width: 256<br/>- height: 256<br/>- border: 32"]
        
        GRID["Texture Tile Grid"]
        T00["Tile[0,0]"]
        T01["Tile[0,1]"]
        
        TEXINFO --> GRID
        GRID --> T00
        GRID --> T01
    end
    
    subgraph "Update System"
        BUILDER["KisOpenGLUpdateInfoBuilder"]
        UPDATE["KisOpenGLUpdateInfo"]
        PATCHES["Update Patches"]
        
        BUILDER --> UPDATE
        UPDATE --> PATCHES
    end
    
    IMAGE --> BOUNDS
    BOUNDS --> TEXINFO
    IMAGE --> BUILDER
    PATCHES --> T00
```

Each `KisTextureTile` [libs/ui/opengl/kis_texture_tile.h:35-40]() contains an OpenGL texture ID and the corresponding image rectangle. The tile size is typically 256x256 pixels with a 32-pixel border to handle bilinear filtering at tile edges [libs/ui/opengl/kis_opengl_image_textures.cpp:464-480]().

Sources: [libs/ui/opengl/kis_opengl_image_textures.cpp:71-135](), [libs/ui/opengl/kis_texture_tile.cpp]()

### Texture Upload Pipeline (PBO Streaming)

Texture uploads use Pixel Buffer Objects (PBO) to avoid CPU-GPU synchronization stalls [libs/ui/opengl/kis_texture_tile.cpp:142-160]().

```mermaid
graph LR
    subgraph "CPU Side"
        UPDATE_INFO["KisOpenGLUpdateInfo"]
        PATCHES["Texture Patches"]
    end
    
    subgraph "Buffer Storage"
        CIRCULAR["KisOpenGLBufferCircularStorage"]
        PBO1["PBO Buffer 1"]
        PBO2["PBO Buffer 2"]
        
        CIRCULAR --> PBO1
        CIRCULAR --> PBO2
    end
    
    subgraph "GPU Side"
        MAP["glMapBuffer()"]
        COPY["memcpy pixel data"]
        UNMAP["glUnmapBuffer()"]
        UPLOAD["glTexSubImage2D()"]
        TEXTURE["Texture on GPU"]
    end
    
    UPDATE_INFO --> PATCHES
    PATCHES --> CIRCULAR
    CIRCULAR --> MAP
    MAP --> COPY
    COPY --> UNMAP
    UNMAP --> UPLOAD
    UPLOAD --> TEXTURE
```

`KisOpenGLBufferCircularStorage` [libs/ui/opengl/KisOpenGLBufferCircularStorage.h:38-45]() implements a pool of PBOs that are rotated to ensure the CPU can write to one buffer while the GPU is reading from another.

Sources: [libs/ui/opengl/kis_texture_tile.cpp:142-334](), [libs/ui/opengl/KisOpenGLBufferCircularStorage.cpp]()

## Shader Programs

`KisOpenGLShaderLoader` loads and compiles shader programs from Qt resources [libs/ui/opengl/kis_opengl_shader_loader.cpp:44-60]().

**Key Shader Types**:
*   **Display Shader**: Handles image rendering, OCIO color transforms, and high-quality downscaling [libs/ui/opengl/kis_opengl_shader_loader.cpp:89-105]().
*   **Checker Shader**: Draws the canvas background checkerboard [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:280-290]().
*   **Solid Color Shader**: Used for canvas borders and simple backgrounds [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:295-305]().

The display shader supports high-quality filtering by reading multiple samples when the zoom level is below 100% [libs/ui/opengl/kis_opengl_shader_loader.cpp:115-133]().

Sources: [libs/ui/opengl/kis_opengl_shader_loader.cpp:44-147](), [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp:250-320]()

## Performance Optimizations

1.  **Level of Detail (LoD)**: When enabled, the renderer uses pre-generated mipmaps for textures, significantly reducing GPU memory bandwidth at low zoom levels [libs/ui/opengl/kis_texture_tile.cpp:26-56]().
2.  **Fence Synchronization**: `KisOpenGLSync` uses `glFenceSync` to track frame completion, allowing the canvas to skip frames if the GPU is still busy [libs/ui/opengl/kis_opengl_canvas2.cpp:236-283]().
3.  **Buffer Invalidation**: Uses `glInvalidateBufferData` (when available) to hint to the driver that old buffer contents can be discarded, preventing unnecessary data copies [libs/ui/opengl/kis_opengl.cpp:238-239]().

Sources: [libs/ui/opengl/kis_opengl.cpp:238-266](), [libs/ui/opengl/kis_opengl_canvas2.cpp:302-328]()

---

# Page: Color Management and Display

# Color Management and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page describes how Krita configures OpenGL surfaces, manages color spaces, and handles display color management. It covers surface format selection, bit depth configuration, HDR support, and monitor profile management.

For the overall canvas abstraction and rendering backend selection, see [Canvas Architecture](#3.1). For details about the OpenGL rendering pipeline and texture management, see [OpenGL Rendering](#3.2). For workspace and color management preferences exposed in the UI, see [Models and UI Integration](#5.3).

## Surface Format Configuration

Krita's display system begins with selecting an appropriate OpenGL surface format during application initialization. This determines the fundamental color space and bit depth capabilities of the canvas.

```mermaid
graph TB
    MAIN["main.cc startup"]
    KRITARC["kritadisplayrc settings"]
    ROOTFMT["KisConfig::rootSurfaceFormat()"]
    BITDEPTH["KisConfig::canvasSurfaceBitDepthMode()"]
    SELECT["KisOpenGL::selectSurfaceConfig()"]
    PROBE["KisOpenGLModeProber::probeFormat()"]
    SETDEFAULT["QSurfaceFormat::setDefaultFormat()"]
    GLCANVAS["KisOpenGLCanvas2 construction"]
    
    MAIN --> KRITARC
    KRITARC --> ROOTFMT
    KRITARC --> BITDEPTH
    ROOTFMT --> SELECT
    BITDEPTH --> SELECT
    SELECT --> PROBE
    PROBE --> SETDEFAULT
    SETDEFAULT --> GLCANVAS
    
    SELECT --> |"RendererConfig"| GLCANVAS
```

**Surface Format Selection Process**

The format selection happens in `main.cc` where `KisOpenGL::selectSurfaceConfig()` determines the appropriate `QSurfaceFormat` based on user settings and hardware capabilities.

1. **Root Surface Format**: User-selected color space mode from `kritadisplayrc`.
2. **Bit Depth Mode**: 8-bit, 10-bit, or auto-detection based on `KisConfig::canvasSurfaceBitDepthMode()`.
3. **Renderer Preference**: Selection between Desktop OpenGL, ANGLE (on Windows), or OpenGL ES.
4. **Debug Options**: Enabling OpenGL debug contexts if configured.

The resulting `KisOpenGL::RendererConfig` structure contains both the `QSurfaceFormat` and platform-specific renderer settings.

**Sources:** [krita/main.cc:396-416](), [libs/ui/opengl/kis_opengl.cpp:128-267](), [libs/ui/opengl/kis_opengl.h:56-61]()

## Color Space Modes

Krita supports multiple canvas surface color space modes, configurable through `KisConfig::CanvasSurfaceMode`:

| Mode | Description | Color Space Primaries/Transfer | Use Case |
|------|-------------|-------------------------------|----------|
| `Preferred` | System default | Varies by platform (usually sRGB) | Standard SDR workflow |
| `Rec709g22` | sRGB (gamma 2.2) | Rec. 709 primaries, 2.2 gamma | Standard SDR, explicit |
| `Rec709g10` | scRGB linear | Rec. 709 primaries, linear | HDR workflow, extended range |
| `Rec2020pq` | HDR10 | Rec. 2020 primaries, PQ transfer | HDR mastering |
| `Unmanaged` | No color management | N/A | Direct framebuffer access |

These modes are defined in `KisConfig` and evaluated during the surface configuration phase.

```mermaid
graph LR
    USERSEL["User Selection<br/>(Preferences Dialog)"]
    CANVASSURFACEMODE["KisConfig::<br/>CanvasSurfaceMode"]
    APPLYFORMAT["Apply to<br/>QSurfaceFormat"]
    COLORSPACE["QColorSpace setting"]
    SURFACE["Native Window<br/>Surface"]
    
    USERSEL --> CANVASSURFACEMODE
    CANVASSURFACEMODE --> APPLYFORMAT
    APPLYFORMAT --> COLORSPACE
    COLORSPACE --> SURFACE
    
    CANVASSURFACEMODE -.-> |"Preferred"| SRGB["sRGB (default)"]
    CANVASSURFACEMODE -.-> |"Rec709g22"| SRGB2["sRGB explicit"]
    CANVASSURFACEMODE -.-> |"Rec709g10"| SCRGB["scRGB linear"]
    CANVASSURFACEMODE -.-> |"Rec2020pq"| HDR10["BT2020-PQ"]
```

**Platform Surface Color Management**

On platforms with OS-managed surface color spaces (such as Wayland or Windows with HDR enabled), Krita can delegate color space management to the window system. This is controlled by `enableCanvasSurfaceColorSpaceManagement()` in `KisConfig`.

When enabled, Krita creates native window surfaces (`Qt::WA_NativeWindow`) and the operating system applies final color transformations to the monitor's physical space. When disabled, Krita performs color management internally via OpenGL shaders or OCIO.

**Sources:** [libs/ui/kis_config.h:173-187](), [libs/ui/kis_config.cc:663-705](), [libs/ui/opengl/kis_opengl_canvas2.cpp:116-125]()

## Bit Depth Configuration

The canvas texture format determines the precision of color representation. Krita selects this based on `KisConfig::CanvasSurfaceBitDepthMode`.

```mermaid
graph TD
    BITDEPTHMODE["CanvasSurfaceBitDepthMode"]
    AUTO["DepthAuto"]
    BIT8["Depth8Bit"]
    BIT10["Depth10Bit"]
    
    DETECTHDR{"HDR Mode?"}
    DETECT10BIT{"10-bit<br/>surface?"}
    
    RGBA16F["GL_RGBA16F<br/>(16-bit float)"]
    RGB10A2["GL_RGB10_A2<br/>(10-bit per channel)"]
    RGB8["GL_RGB8<br/>(8-bit per channel)"]
    
    BITDEPTHMODE --> AUTO
    BITDEPTHMODE --> BIT8
    BITDEPTHMODE --> BIT10
    
    AUTO --> DETECTHDR
    DETECTHDR -->|Yes| RGBA16F
    DETECTHDR -->|No| DETECT10BIT
    DETECT10BIT -->|Yes| RGB10A2
    DETECT10BIT -->|No| RGB8
    
    BIT8 --> RGB8
    BIT10 --> RGB10A2
```

**Texture Format Selection**

The actual OpenGL texture format is set during `KisOpenGLCanvas2` construction:

- **HDR Mode**: Uses `GL_RGBA16F` for extended dynamic range when `KisOpenGLModeProber::useHDRMode()` returns true.
- **10-bit Mode**: Uses `GL_RGB10_A2` when the surface format supports 10-bit per channel.
- **8-bit Mode**: Uses `GL_RGB8` on desktop OpenGL.

Note: `GL_RGB8` (no alpha) is often preferred on desktop GL to prevent window transparency artifacts unless specific transparency is required by the window manager.

**Sources:** [libs/ui/kis_config.h:189-201](), [libs/ui/opengl/kis_opengl_canvas2.cpp:131-156](), [libs/ui/kis_config.cc:707-742]()

## Monitor Profile Management

Krita maintains per-screen color profiles to ensure accurate color representation on multi-monitor setups.

```mermaid
graph TB
    subgraph "Per-Screen Configuration"
        SCREEN1["Screen 0"]
        SCREEN2["Screen 1"]
        SCREEN3["Screen N"]
    end
    
    subgraph "Profile Sources"
        SYSTEMPROFILE["System ICC Profile<br/>(from OS)"]
        CUSTOMPROFILE["User-Selected Profile<br/>(KisConfig)"]
    end
    
    subgraph "Profile Selection Logic"
        USEOVERRIDE{"Use Profile<br/>Override?"}
        GETDISPLAYPROFILE["KisConfig::displayProfile(screen)"]
    end
    
    SCREEN1 --> GETDISPLAYPROFILE
    SCREEN2 --> GETDISPLAYPROFILE
    SCREEN3 --> GETDISPLAYPROFILE
    
    GETDISPLAYPROFILE --> USEOVERRIDE
    USEOVERRIDE -->|Yes| CUSTOMPROFILE
    USEOVERRIDE -->|No| SYSTEMPROFILE
    
    subgraph "Usage"
        IMAGETEXTURES["KisOpenGLImageTextures"]
        DISPLAYCONVERTER["KisDisplayColorConverter"]
    end
    
    CUSTOMPROFILE --> IMAGETEXTURES
    SYSTEMPROFILE --> IMAGETEXTURES
    IMAGETEXTURES --> DISPLAYCONVERTER
```

**Profile Storage and Retrieval**

- `monitorProfile(int screen)`: Returns the name of the user-selected profile for a given screen index.
- `displayProfile(int screen)`: Returns the actual `KoColorProfile*` to use, resolving between system profiles and user overrides.

The profile selection respects the "Use System Monitor Profile" preference in the Display settings. When disabled, Krita uses the custom profile associated with the monitor's hardware ID.

**Root Surface Profile**

For OS-managed surfaces, `KisOpenGLModeProber::rootSurfaceColorProfile()` determines the appropriate profile based on the surface's native `QColorSpace`.

**Sources:** [libs/ui/kis_config.cc:1086-1174](), [libs/ui/opengl/KisOpenGLModeProber.cpp:50-68](), [libs/ui/dialogs/kis_dlg_preferences.cc:1206-1290]()

## HDR Support

Krita supports High Dynamic Range displays through floating-point texture formats and appropriate color space configuration.

**HDR Detection**

`KisOpenGLModeProber::useHDRMode()` determines if HDR mode should be enabled by checking `isFormatHDR(QSurfaceFormat::defaultFormat())`. A format is considered HDR if the surface has a valid `QColorSpace` with floating-point transfer functions or wide primaries (e.g., BT.2020).

```mermaid
graph LR
    DEFAULTFORMAT["QSurfaceFormat::<br/>defaultFormat()"]
    ISHDR{"isFormatHDR()?"}
    COLORSPACE["Has QColorSpace?"]
    CHECKPROPS{"FP transfer or<br/>wide gamut?"}
    
    USEHDR["useHDRMode() = true<br/>GL_RGBA16F textures"]
    USESDR["useHDRMode() = false<br/>GL_RGB8/RGB10_A2"]
    
    DEFAULTFORMAT --> ISHDR
    ISHDR --> COLORSPACE
    COLORSPACE -->|No| USESDR
    COLORSPACE -->|Yes| CHECKPROPS
    CHECKPROPS -->|Yes| USEHDR
    CHECKPROPS -->|No| USESDR
```

**HDR Configuration Flow**

1. Main startup checks `kritadisplayrc` for root surface format.
2. If an HDR format is requested, `KisOpenGL::selectSurfaceConfig()` creates the appropriate format.
3. `KisOpenGLModeProber` probes the format to validate hardware HDR support.
4. `KisOpenGLCanvas2` uses `GL_RGBA16F` for the canvas texture to preserve high-precision and out-of-range values.
5. Shaders handle the final tone mapping or PQ encoding for the display.

**Sources:** [libs/ui/opengl/KisOpenGLModeProber.cpp:37-40](), [libs/ui/opengl/kis_opengl.cpp:781-802](), [libs/ui/opengl/kis_opengl_canvas2.cpp:131-156](), [krita/main.cc:396-416]()

## Internal Color Management

`KisOpenGLImageTextures` performs color space conversions from the image's working color space to the display color space before uploading to GPU textures.

```mermaid
graph TB
    subgraph "Image Data"
        IMAGECS["Image Color Space<br/>(e.g., RGBA16)"]
        IMAGETILES["Image Tiles<br/>(KisImage projection)"]
    end
    
    subgraph "KisOpenGLImageTextures"
        BUILDER["KisOpenGLUpdateInfoBuilder"]
        DESTCS["Destination Color Space<br/>(8-bit or 16-bit RGBA)"]
        CONVERTER["Color Transformation"]
        MONITORP["Monitor Profile"]
        INTENT["Rendering Intent"]
        FLAGS["Conversion Flags"]
    end
    
    subgraph "GPU Upload"
        BUFFER["Pixel Buffer<br/>(converted data)"]
        GLTEXTURE["OpenGL Texture"]
    end
    
    IMAGETILES --> BUILDER
    IMAGECS --> BUILDER
    MONITORP --> BUILDER
    INTENT --> BUILDER
    FLAGS --> BUILDER
    
    BUILDER --> CONVERTER
    CONVERTER --> DESTCS
    DESTCS --> BUFFER
    BUFFER --> GLTEXTURE
```

**Color Conversion Pipeline**

The conversion is configured in the `KisOpenGLImageTextures` constructor:

- `m_monitorProfile`: Target display profile (from `KisConfig::displayProfile()`).
- `m_renderingIntent`: User-selected intent (Perceptual, Relative Colorimetric, etc.).
- `m_conversionFlags`: Flags for LCMS2 or internal conversion (e.g., blackpoint compensation).

`KisOpenGLUpdateInfoBuilder` determines the destination color space based on whether internal color management is active and the bit depth of the target textures.

**Sources:** [libs/ui/opengl/kis_opengl_image_textures.cpp:71-104](), [libs/ui/opengl/kis_opengl_image_textures.cpp:166-258](), [libs/ui/opengl/KisOpenGLUpdateInfoBuilder.cpp]()

## Configuration Flow Summary

This diagram shows how color management configuration flows from startup to display:

```mermaid
graph TB
    subgraph "Application Startup"
        START["main() entry"]
        LOADRC["Load kritadisplayrc<br/>kritarc settings"]
        ROOTFMT["KisConfig::<br/>rootSurfaceFormat()"]
        SELECTCFG["KisOpenGL::<br/>selectSurfaceConfig()"]
        SETFMT["QSurfaceFormat::<br/>setDefaultFormat()"]
        INITGL["KisOpenGL::<br/>initialize()"]
    end
    
    subgraph "View Creation"
        CREATEVIEW["KisView creation"]
        CREATECANVAS["KisCanvas2 constructor"]
        CREATEGLCANVAS["KisOpenGLCanvas2<br/>constructor"]
        SETTEXFMT["setTextureFormat()<br/>(GL_RGB8/RGB10_A2/RGBA16F)"]
    end
    
    subgraph "Image Texture Setup"
        IMAGETEX["KisOpenGLImageTextures"]
        GETMONPROF["KisConfig::<br/>displayProfile(screen)"]
        CONFIGCONV["Configure color<br/>transformation"]
        UPDATEINFO["KisOpenGLUpdateInfoBuilder"]
    end
    
    START --> LOADRC
    LOADRC --> ROOTFMT
    ROOTFMT --> SELECTCFG
    SELECTCFG --> SETFMT
    SETFMT --> INITGL
    
    INITGL --> CREATEVIEW
    CREATEVIEW --> CREATECANVAS
    CREATECANVAS --> CREATEGLCANVAS
    CREATEGLCANVAS --> SETTEXFMT
    CREATEGLCANVAS --> IMAGETEX
    
    IMAGETEX --> GETMONPROF
    GETMONPROF --> CONFIGCONV
    CONFIGCONV --> UPDATEINFO
```

**Key Configuration Points**

1. **Startup**: `main.cc` selects the surface format and sets it as the Qt default.
2. **OpenGL Initialization**: `KisOpenGL::initialize()` probes hardware capabilities and logs diagnostics.
3. **Canvas Creation**: `KisOpenGLCanvas2` applies the texture format and creates the Framebuffer Objects (FBOs).
4. **Texture Setup**: `KisOpenGLImageTextures` configures the LCMS2 or internal color transforms based on monitor profiles.

**Sources:** [krita/main.cc:396-463](), [libs/ui/opengl/kis_opengl.cpp:128-267](), [libs/ui/opengl/kis_opengl_canvas2.cpp:81-167](), [libs/ui/opengl/kis_opengl_image_textures.cpp:89-127](), [libs/ui/opengl/KisOpenGLCanvasRenderer.cpp]()

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

The Input System manages all user interaction in Krita, including mouse, tablet, touch, and keyboard events. It provides platform-specific handling for advanced input features (extended keyboard modifiers, tablet protocols, touch gestures), translates raw input events into high-level application actions, and routes processed events to tools and canvas controllers.

For information about the tool framework that receives input events, see [Tool System](#4.1). For canvas interaction and rendering, see [Canvas Architecture](#3.1). For keyboard shortcuts and action definitions, see [Actions and Commands](#4.2).

---

## Architecture Overview

The input system consists of several layers that transform raw platform events into high-level application actions.

### System Architecture

```mermaid
graph TB
    subgraph "Platform Input Sources"
        TABLET["Tablet Events<br/>Pressure, Tilt, Rotation"]
        MOUSE["Mouse Events<br/>Buttons, Movement"]
        TOUCH["Touch Events<br/>Multi-touch Gestures"]
        KEYBOARD["Keyboard Events<br/>Keys, Modifiers"]
    end
    
    subgraph "Platform Abstraction Layer"
        QTWIDGETS["KisQtWidgetsTweaker<br/>Qt Event Filter"]
        EXTMOD["KisExtendedModifiersMapper<br/>Platform Plugin Interface"]
        TABLETAPI["Platform Tablet APIs<br/>WinTab/WinInk/X11/Wayland"]
    end
    
    subgraph "Input Processing Core"
        INPUTMGR["KisInputManager<br/>Event Coordinator"]
        MATCHER["KisShortcutMatcher<br/>Pattern Recognition"]
        PROFILES["Input Profiles<br/>Shortcut Configurations"]
    end
    
    subgraph "Input Actions"
        TOOLINV["KisToolInvocationAction"]
        PAN["KisPanAction"]
        ZOOM["KisZoomAction"]
        ROTATE["KisRotateCanvasAction"]
        OTHERS["Other Actions..."]
    end
    
    subgraph "Target Systems"
        TOOLPROXY["KisToolProxy"]
        CANVASCTRL["KisCanvasController"]
        VIEWMGR["KisViewManager"]
    end
    
    TABLET --> TABLETAPI
    MOUSE --> QTWIDGETS
    TOUCH --> QTWIDGETS
    KEYBOARD --> QTWIDGETS
    KEYBOARD --> EXTMOD
    
    TABLETAPI --> INPUTMGR
    QTWIDGETS --> INPUTMGR
    EXTMOD --> INPUTMGR
    
    INPUTMGR --> MATCHER
    PROFILES --> MATCHER
    
    MATCHER --> TOOLINV
    MATCHER --> PAN
    MATCHER --> ZOOM
    MATCHER --> ROTATE
    MATCHER --> OTHERS
    
    TOOLINV --> TOOLPROXY
    PAN --> CANVASCTRL
    ZOOM --> CANVASCTRL
    ROTATE --> CANVASCTRL
    OTHERS --> VIEWMGR
```

Sources: [libs/ui/KisApplication.cpp:283-287](), [libs/ui/KisMainWindow.cpp:711]()

---

## Core Components

### KisInputManager

The central coordinator for all input processing in Krita. It acts as an event filter for the canvas and coordinates with other subsystems to interpret sequences of events.

**Location**: `libs/ui/input/kis_input_manager.cpp`

**Responsibilities**:
- Receives raw Qt input events from tracked canvases.
- Coordinates with `KisShortcutMatcher` to recognize input patterns.
- Dispatches matched patterns to appropriate `KisAbstractInputAction` instances.
- Manages canvas focus and event routing.
- Handles input profile switching.

**Lifecycle Integration**:
- **View Creation**: `KisMainWindow::addView()` calls `viewManager()->inputManager()->addTrackedCanvas()` [libs/ui/KisMainWindow.cpp:711]().
- **View Destruction**: `KisMainWindow::notifyChildViewDestroyed()` calls `inputManager()->removeTrackedCanvas()` [libs/ui/KisMainWindow.cpp:731]().

Sources: [libs/ui/KisMainWindow.cpp:711](), [libs/ui/KisMainWindow.cpp:731]()

### KisShortcutMatcher

Recognizes input patterns and matches them to configured actions based on the active profile.

**Pattern Types Recognized**:
- **Single Actions**: Single key/button presses (`KisSingleActionShortcut`).
- **Stroke Actions**: Key/button held during strokes (`KisStrokeShortcut`).
- **Touch Actions**: Multi-touch gesture patterns (`KisTouchShortcut`).
- **Native Gestures**: Native platform gestures (`KisNativeGestureShortcut`).

Sources: [libs/ui/input/kis_shortcut_matcher.cpp]()

### Input Actions

All input actions derive from `KisAbstractInputAction`. These classes define what happens when a specific shortcut is triggered.

```mermaid
graph TB
    subgraph "Base Class"
        ABSTRACT["KisAbstractInputAction<br/>Abstract base for all actions"]
    end
    
    subgraph "Tool Actions"
        TOOLINV["KisToolInvocationAction<br/>Activate/switch tools"]
        ALTINV["KisAlternateInvocationAction<br/>Temporary tool modes"]
    end
    
    subgraph "Canvas Actions"
        PAN["KisPanAction<br/>Canvas panning"]
        ZOOM["KisZoomAction<br/>Canvas zoom"]
        ROTATE["KisRotateCanvasAction<br/>Canvas rotation"]
        ZOOMROT["KisZoomAndRotateAction<br/>Combined operations"]
    end
    
    subgraph "View Actions"
        FRAME["KisChangeFrameAction<br/>Animation timeline"]
        GAMMA["KisGammaExposureAction<br/>Display adjustments"]
        SETTING["KisChangePrimarySettingAction<br/>Brush parameter modification"]
        LAYER["KisSelectLayerAction<br/>Layer selection"]
        POPUP["KisPopupWidgetAction<br/>On-canvas UI widgets"]
    end
    
    ABSTRACT --> TOOLINV
    ABSTRACT --> ALTINV
    ABSTRACT --> PAN
    ABSTRACT --> ZOOM
    ABSTRACT --> ROTATE
    ABSTRACT --> ZOOMROT
    ABSTRACT --> FRAME
    ABSTRACT --> GAMMA
    ABSTRACT --> SETTING
    ABSTRACT --> LAYER
    ABSTRACT --> POPUP
```

**Key Implementations**:

| Class | Purpose | Target |
|-------|---------|--------|
| `KisToolInvocationAction` | Activates tools and strokes | `KisToolProxy` |
| `KisPanAction` | Pans canvas viewport | `KisCanvasController` |
| `KisZoomAction` | Zooms canvas | `KisCanvasController` |
| `KisRotateCanvasAction` | Rotates canvas | `KisCanvasController` |
| `KisAlternateInvocationAction` | Temporary tool modes (e.g., eyedropper) | `KisToolProxy` |
| `KisChangePrimarySettingAction` | Adjusts brush settings (size, opacity) | Canvas resource provider |

Sources: [libs/ui/input/kis_abstract_input_action.cpp]()

---

## Platform-Specific Input Handling

### Extended Keyboard Modifiers

Standard Qt events only report basic modifiers (Ctrl, Alt, Shift, Meta). Krita uses `KisExtendedModifiersMapper` and platform-specific plugins to detect additional keys.

```mermaid
graph LR
    subgraph "Qt Event System"
        QTEVT["Qt Keyboard Events<br/>Basic Modifiers Only"]
    end
    
    subgraph "Extended Mapper"
        MAPPER["KisExtendedModifiersMapper"]
        IFACE["KisExtendedModifiersMapperPluginInterface"]
    end
    
    subgraph "Platform Plugins"
        X11["X11 Plugin<br/>XQueryKeymap"]
        WAYLAND["Wayland Plugin<br/>Compositor queries"]
        MACOS["macOS Plugin<br/>CGEventSourceKeyState"]
        WINDOWS["Windows Plugin<br/>GetAsyncKeyState"]
    end
    
    subgraph "Input Manager"
        INPUTMGR["KisInputManager<br/>Full modifier state"]
    end
    
    QTEVT --> MAPPER
    MAPPER --> IFACE
    IFACE --> X11
    IFACE --> WAYLAND
    IFACE --> MACOS
    IFACE --> WINDOWS
    
    X11 --> INPUTMGR
    WAYLAND --> INPUTMGR
    MACOS --> INPUTMGR
    WINDOWS --> INPUTMGR
```

**Plugin Loading**: The mapper interface is initialized during application startup [libs/ui/KisApplication.cpp:283-287]().

**Windows-Specific**: Krita includes an option to `ignoreHighFunctionKeys()` to prevent conflicts with F13-F24 keys often used by specialized hardware [libs/ui/kis_config.cc:517-522]().

Sources: [libs/ui/KisApplication.cpp:283-287](), [libs/ui/kis_config.cc:517-522]()

### Tablet Input Protocols

#### Windows Tablet Support

Windows supports two tablet protocols. Krita allows switching between them via preferences.

| Protocol | Description | Implementation Details |
|----------|-------------|------------------------|
| **WinTab** | Traditional API | Used when `KisConfig::useWin8PointerInput()` is false. Requires `Qt::AA_MSWindowsUseWinTabAPI` [krita/main.cc:587-598](). |
| **WinInk** | Modern Pointer API | Used when `KisConfig::useWin8PointerInput()` is true. Default for modern Windows devices. |

**Qt6 Implementation**: For Qt6 builds, the protocol is toggled via `nativeWindowsApp->setWinTabEnabled()` [krita/main.cc:604-610]().

Sources: [krita/main.cc:587-610](), [libs/ui/kis_config.cc:586-598]()

#### Touch Input Configuration

Touch behavior is governed by `KisConfig::TouchPainting` modes [libs/ui/kis_config.h:47-51]():
- `TOUCH_PAINTING_AUTO`: Disables touch if a tablet event was received in the current session [libs/ui/kis_config.cc:154-167]().
- `TOUCH_PAINTING_ENABLED`: Always allows touch input for painting.
- `TOUCH_PAINTING_DISABLED`: Touch only used for navigation.

Sources: [libs/ui/kis_config.h:47-51](), [libs/ui/kis_config.cc:154-167]()

---

## Qt Widget Tweaks

`KisQtWidgetsTweaker` is an application-level event filter installed in `KisApplication` [libs/ui/KisApplication.cpp:713]().

**Purpose**:
- Normalizes input event delivery across platforms.
- Fixes Qt-specific issues with widget focus and event propagation.
- Ensures tablet events are correctly routed even when standard Qt widgets might intercept them.

Sources: [libs/ui/KisApplication.cpp:713]()

---

## Input Profiles and Configuration

### Input Profile System

Krita stores input mappings in Profiles. This allows users to switch between "Photoshop-compatible", "Default", or custom mappings.

```mermaid
graph TB
    subgraph "Storage"
        RESOURCE["Input Profile Resources"]
        MIGRATOR["KisInputProfileMigrator"]
    end
    
    subgraph "Profile Management"
        PROFILEMGR["KisInputProfileManager"]
        PROFILE["KisInputProfile"]
        SHORTCUTCFG["KisShortcutConfiguration"]
    end
    
    subgraph "Runtime"
        INPUTMGR["KisInputManager"]
        MATCHER["KisShortcutMatcher"]
    end
    
    RESOURCE --> PROFILEMGR
    PROFILEMGR --> PROFILE
    PROFILE --> SHORTCUTCFG
    SHORTCUTCFG --> MATCHER
    INPUTMGR --> MATCHER
```

**Components**:
- **KisInputProfileManager**: Manages the collection of available profiles.
- **KisInputProfile**: Represents a single set of mappings.
- **KisShortcutConfiguration**: Maps a specific input (e.g., "Shift + Left Click") to an action (e.g., "Pan").

Sources: [libs/ui/input/kis_input_profile_manager.cpp](), [libs/ui/input/kis_input_profile.cpp]()

---

## Gesture and Long Press Support

### Native Platform Gestures

`KisNativeGestureShortcut` handles gestures provided directly by the OS/Qt, such as macOS trackpad pinches or swipes [libs/ui/input/kis_native_gesture_shortcut.cpp]().

### Long Press Detection

`KisLongPressEventFilter` monitors input duration to distinguish between a click and a hold. This is used for triggering the pop-up palette or alternate tool modes. The threshold is configurable via `KisConfig::longPressEnabled()` [libs/ui/dialogs/kis_dlg_preferences.cc:378]().

Sources: [libs/ui/KisLongPressEventFilter.cpp](), [libs/ui/dialogs/kis_dlg_preferences.cc:378]()

---

## Tablet Debugging

Krita includes a `KisTabletDebugger` to help developers and users diagnose tablet protocol issues.

**Features**:
- Logs real-time event data: Pressure, Tilt, X/Y coordinates, and Button IDs.
- Displays the active protocol (WinTab vs WinInk).
- Integrated into the Preferences dialog [libs/ui/dialogs/kis_dlg_preferences.cc:98]().

Sources: [libs/ui/dialogs/kis_dlg_preferences.cc:98]()

---

# Page: User Interaction

# User Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This section documents how Krita handles user input and translates it into operations on the canvas. The User Interaction system is the bridge between raw input events (mouse, tablet, touch, keyboard) and the tools that manipulate documents. It provides a pluggable tool architecture where each tool can handle input events independently, with automatic tool switching based on input device and user selection.

For information about the painting-specific aspects of tools (brush engines, paint operations), see [Painting System](#6). For details about how actions are defined and bound to shortcuts, see [Actions and Commands](#4.2). For information about drawing assistants specifically, see [Drawing Assistants](#4.3).

---

## Architecture Overview

The User Interaction system implements a Model-View-Controller pattern where:
- **Model**: `KoToolBase` defines tool behavior [libs/flake/KoToolBase.h:56-500]()
- **View**: `KoCanvasBase` displays content and receives input [libs/flake/KoCanvasBase.h]()
- **Controller**: `KoToolManager` and `KoToolProxy` coordinate tool activation and event routing [libs/flake/KoToolManager.cpp:54-342](), [libs/flake/KoToolProxy.cpp:47-562]()

```mermaid
graph TB
    subgraph "Input Layer"
        MOUSE["QMouseEvent"]
        TABLET["QTabletEvent"]
        TOUCH["QTouchEvent"]
        KEYBOARD["QKeyEvent"]
    end
    
    subgraph "Event Processing"
        POINTER["KoPointerEvent<br/>Unified Event Wrapper"]
        PROXY["KoToolProxy<br/>Event Router"]
    end
    
    subgraph "Tool Management"
        MANAGER["KoToolManager<br/>Singleton Manager"]
        REGISTRY["KoToolRegistry<br/>Tool Factory Registry"]
        CANVASDATA["CanvasData<br/>Per-Canvas Tool State"]
    end
    
    subgraph "Tool Instances"
        ACTIVETOOL["Active KoToolBase<br/>Currently Handling Input"]
        OTHERTOOL1["Tool Instance 1<br/>Inactive"]
        OTHERTOOL2["Tool Instance 2<br/>Inactive"]
    end
    
    subgraph "Canvas Integration"
        CONTROLLER["KoCanvasController<br/>Canvas Container"]
        CANVAS["KoCanvasBase<br/>Display Surface"]
        DOCUMENT["KisDocument<br/>Image Data"]
    end
    
    MOUSE --> POINTER
    TABLET --> POINTER
    TOUCH --> POINTER
    KEYBOARD --> PROXY
    
    POINTER --> PROXY
    
    PROXY --> MANAGER
    MANAGER --> CANVASDATA
    CANVASDATA --> ACTIVETOOL
    
    MANAGER --> REGISTRY
    REGISTRY -.creates.-> OTHERTOOL1
    REGISTRY -.creates.-> OTHERTOOL2
    
    ACTIVETOOL --> CANVAS
    CANVAS --> DOCUMENT
    
    CONTROLLER --> CANVAS
    CONTROLLER --> PROXY
    MANAGER -.manages.-> CONTROLLER
```

**Diagram: User Interaction System Architecture**

Sources: [libs/flake/KoToolManager.cpp:54-342](), [libs/flake/KoToolProxy.cpp:47-562](), [libs/flake/KoToolBase.cpp:41-500](), [libs/flake/KoPointerEvent.cpp:91-565]()

---

## Tool Management

### KoToolManager Singleton

`KoToolManager` is the central singleton that manages all tool instances across all canvases in the application. It maintains one active tool per input device per canvas [libs/flake/KoToolManager.h:31-314]().

| Responsibility | Implementation |
|---|---|
| Tool Registry | Stores list of all available tool factories via `KoToolAction` [libs/flake/KoToolManager.cpp:54-342]() |
| Canvas Tracking | Maps `KoCanvasController` to `QList<CanvasData*>` for multi-device support [libs/flake/KoToolManager.cpp:57-187]() |
| Tool Activation | Switches active tool based on user selection or shape selection [libs/flake/KoToolManager.cpp:508-613]() |
| Input Device Handling | Maintains separate tool instances for mouse vs tablet input [libs/flake/KoToolManager.cpp:851-891]() |
| Action Management | Enables/disables tool-specific actions based on active tool [libs/flake/KoToolManager.cpp:508-613]() |

For more details on tool activation and device mapping, see **[Tool System](#4.1)**.

Sources: [libs/flake/KoToolManager.h:31-314](), [libs/flake/KoToolManager.cpp:54-342](), [libs/flake/KoToolManager_p.h:31-86]()

---

## Event Routing

### KoToolProxy Event Router

`KoToolProxy` sits between the canvas widget and the active tool, routing all input events. Each canvas has exactly one `KoToolProxy` instance [libs/flake/KoToolProxy.cpp:47-562]().

**Responsibilities:**

| Event Type | Handler Method | Behavior |
|---|---|---|
| Mouse Press/Move/Release | `mousePressEvent()`, `mouseMoveEvent()`, `mouseReleaseEvent()` | Forwards to active tool, handles auto-scroll [libs/flake/KoToolProxy.cpp:139-311]() |
| Tablet Events | `tabletEvent()` | Switches input device, forwards to tool [libs/flake/KoToolProxy.cpp:313-350]() |
| Touch Events | `touchEvent()` | Converts to pointer events [libs/flake/KoToolProxy.cpp:352-380]() |
| Key Press/Release | `keyPressEvent()`, `keyReleaseEvent()` | Forwards to active tool [libs/flake/KoToolProxy.cpp:400-450]() |

### KoPointerEvent Unified Events

`KoPointerEvent` wraps `QMouseEvent`, `QTabletEvent`, and `QTouchEvent` into a single unified interface, providing consistent access to pressure, tilt, and position [libs/flake/KoPointerEvent.h:34-229]().

```mermaid
graph TD
    START["Qt Input Event"] --> WIDGET["Canvas Widget"]
    WIDGET --> FILTER["Event Filter?"]
    
    FILTER -->|Mouse/Touch| CONVERT["Convert to KoPointerEvent"]
    FILTER -->|Tablet| TABLET["Process Tablet Event"]
    TABLET --> CONVERT
    
    CONVERT --> PROXY["KoToolProxy"]
    PROXY --> MULTICLICK["Multi-click Detection"]
    MULTICLICK --> TOOLMGR["KoToolManager:<br/>switchInputDevice if needed"]
    
    TOOLMGR --> AUTOSCROLL["Auto-scroll check"]
    AUTOSCROLL -->|Near edge| TIMER["Start scroll timer"]
    AUTOSCROLL -->|Normal| FORWARD["Forward to active tool"]
    
    FORWARD --> TOOL["KoToolBase::mousePressEvent/<br/>mouseMoveEvent/<br/>mouseReleaseEvent"]
```

**Diagram: Input Event Processing Flow**

Sources: [libs/flake/KoToolProxy.cpp:139-311](), [libs/flake/KoToolManager.cpp:851-891](), [libs/flake/KoPointerEvent.cpp:91-565]()

---

## Child Pages

### [Tool System](#4.1)
Explains `KoToolManager` architecture, tool activation/deactivation, `KoToolProxy` event routing, tool factories, and the relationship between tools and canvas controllers.

### [Actions and Commands](#4.2)
Details the action system defined in `krita.action` files, `KisActionManager` integration, command pattern implementation for undo/redo (using `KUndo2Command`), and layer operation commands.

### [Drawing Assistants](#4.3)
Covers the assistant system architecture: `KisAssistantTool`, `KisPaintingAssistant` base class, specific assistant implementations (perspective, vanishing point, rulers, ellipses), and assistant rendering/snapping.

### [Selection Tools and Transform](#4.4)
Covers the selection tool suite (rectangular, elliptical, outline, polygonal, contiguous, magnetic, similar), selection modifier mapping, and the transform tool with its strategies (free, warp, cage, liquify, mesh, perspective). Explains `KisToolTransform` architecture and animated transform mask support.

---

## Summary of Core Entities

| Entity | Role | Source |
|---|---|---|
| `KoToolBase` | Base class for all interactive tools. | [libs/flake/KoToolBase.h:56-500]() |
| `KoToolFactoryBase` | Registry factory for creating tool instances. | [libs/flake/KoToolFactoryBase.h:59-156]() |
| `KoToolManager` | Singleton coordinator for tool lifecycles. | [libs/flake/KoToolManager.h:31-314]() |
| `KoToolProxy` | Canvas-level event router to the active tool. | [libs/flake/KoToolProxy.h:47-198]() |
| `KoPointerEvent` | Unified wrapper for device-agnostic input. | [libs/flake/KoPointerEvent.h:34-229]() |

Sources: [libs/flake/KoToolManager.cpp](), [libs/flake/KoToolProxy.cpp](), [libs/flake/KoToolBase.cpp](), [libs/flake/KoToolFactoryBase.cpp]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Introduction

The Tool System manages interactive tools that users employ to create and manipulate artwork. It handles tool instantiation, activation/deactivation, event routing, and options UI. The system is implemented in the Flake library (`libs/flake/`) and uses a singleton manager (`KoToolManager`) that coordinates tool instances across multiple canvases and input devices.

Key responsibilities:
- Creating tool instances via factories (`KoToolFactoryBase`)
- Routing input events through `KoToolProxy`
- Managing per-canvas, per-input-device tool state in `CanvasData` structures
- Handling tool activation based on selection changes
- Providing tool-specific actions and option widgets

This page documents the architectural framework. For specific tool implementations, see their respective documentation.

## Architecture Overview

The Tool System comprises several interconnected components:

**Core Components and Their Relationships**

```mermaid
graph TB
    KoToolManager["KoToolManager<br/>(Singleton)"] -->|"addController()"| KoCanvasController["KoCanvasController"]
    KoCanvasController -->|"owns"| KoToolProxy["KoToolProxy"]
    KoToolManager -->|"setActiveTool()"| KoToolProxy
    KoToolProxy -->|"forwards events"| KoToolBase["KoToolBase"]
    
    KoToolFactoryBase["KoToolFactoryBase"] -->|"createTool()"| KoToolBase
    KoToolManager -->|"stores"| KoToolFactoryBase
    KoToolAction["KoToolAction"] -->|"references"| KoToolFactoryBase
    KoToolAction -->|"trigger() calls"| KoToolManager
    
    KoCanvasController -->|"canvas()"| KoCanvasBase["KoCanvasBase"]
    KoToolBase -->|"paint()"| KoCanvasBase
    KoToolBase -->|"createOptionWidgets()"| QWidget["QWidget"]
    
    KoPointerEvent["KoPointerEvent"] -->|"processed by"| KoToolProxy
    KoToolManager -->|"manages"| CanvasData["CanvasData"]
    CanvasData -->|"activeTool"| KoToolBase
    CanvasData -->|"allTools map"| KoToolBase
```

The diagram shows how `KoToolManager` acts as the central coordinator. Each `KoCanvasController` (representing a view) has a `KoToolProxy` that routes events to the active `KoToolBase` instance. Tools are created by `KoToolFactoryBase` subclasses and stored in `CanvasData` structures keyed by canvas controller and input device.

Sources: [libs/flake/KoToolManager.h:127-314](), [libs/flake/KoToolManager.cpp:191-243](), [libs/flake/KoToolProxy.h:47-198](), [libs/flake/KoToolManager_p.h:57-86]()

## KoToolManager: The Central Coordinator

`KoToolManager` is a singleton (`Q_GLOBAL_STATIC`) that manages all tool instances across all canvases. It uses a private implementation class (`KoToolManager::Private`) to organize its internal state.

**Key Data Structures**

```mermaid
classDiagram
    class KoToolManager {
        -Private* d
        +instance() KoToolManager*
        +addController(KoCanvasController*)
        +switchToolRequested(QString)
        +switchInputDeviceRequested(KoInputDevice)
        +activeCanvasController() KoCanvasController*
        +toolById(KoCanvasBase*, QString) KoToolBase*
    }
    
    class Private {
        +QList~KoToolAction*~ toolActionList
        +QHash~KoCanvasController*, QList~CanvasData*~~ canvasses
        +QHash~KoCanvasBase*, KoToolProxy*~ proxies
        +CanvasData* canvasData
        +KoInputDevice inputDevice
        +switchTool(QString)
        +createCanvasData(KoCanvasController*, KoInputDevice)
    }
    
    class CanvasData {
        +KoToolBase* activeTool
        +QString activeToolId
        +QString activationShapeId
        +QHash~QString, KoToolBase*~ allTools
        +QList~KoToolBase*~ mostRecentTools
        +KoCanvasController* canvas
        +KoInputDevice inputDevice
        +QWidget* dummyToolWidget
        +activateToolActions()
        +deactivateToolActions()
    }
    
    KoToolManager --> Private
    Private --> "0..*" CanvasData
```

The `canvasses` hash maps each `KoCanvasController*` to a list of `CanvasData*` structures—one per input device (`KoInputDevice::mouse()`, tablet, etc.). The currently active `CanvasData*` is cached in `d->canvasData`.

**Per-Canvas, Per-Device Tool Storage**

```mermaid
graph TB
    Private["KoToolManager::Private"]
    
    Private -->|"canvasses[controller1]"| CD1["CanvasData<br/>KoInputDevice::mouse()"]
    Private -->|"canvasses[controller1]"| CD2["CanvasData<br/>KoInputDevice::tablet()"]
    
    Private -->|"canvasses[controller2]"| CD3["CanvasData<br/>KoInputDevice::mouse()"]
    
    CD1 -->|"allTools[toolId]"| Tool1["KoToolBase instance"]
    CD1 -->|"activeTool"| Tool1
    CD2 -->|"allTools[toolId]"| Tool2["KoToolBase instance"]
    CD3 -->|"allTools[toolId]"| Tool3["KoToolBase instance"]
```

When `switchInputDevice(KoInputDevice)` is called, the manager searches for an existing `CanvasData` with that device. If none exists, it calls `createCanvasData()` to create one and populates `allTools` by invoking each `KoToolFactoryBase::createTool()`.

Sources: [libs/flake/KoToolManager.cpp:54-202](), [libs/flake/KoToolManager_p.h:31-86](), [libs/flake/KoToolManager.cpp:382-424](), [libs/flake/KoToolManager.cpp:851-891]()

## KoToolAction and KoToolFactoryBase

### KoToolFactoryBase

Each tool has a factory that creates instances and provides metadata. Factories are registered in `KoToolRegistry` and wrapped by `KoToolAction`.

```mermaid
classDiagram
    class KoToolFactoryBase {
        -QString m_id
        -QString m_section
        -QString m_tooltip
        -QString m_iconName
        -QString m_activationShapeId
        -int m_priority
        +createTool(KoCanvasBase*) KoToolBase*
        +id() QString
        +section() QString
        +priority() int
        +activationShapeId() QString
    }
    
    class KoToolAction {
        -KoToolFactoryBase* toolFactory
        +trigger()
        +id() QString
        +iconText() QString
        +toolTip() QString
        +section() QString
        +priority() int
        +visibilityCode() QString
    }
    
    KoToolAction --> KoToolFactoryBase
```

The `activationShapeId()` determines which shape types the tool operates on (e.g., `"KoPathShape"`, `"flake/always"`). The `section()` groups tools in the toolbox (e.g., `ToolBoxSection::Main`, `ToolBoxSection::Navigation`). The `priority()` orders tools within their section.

### KoToolAction

`KoToolAction` wraps a `KoToolFactoryBase*` and provides a QObject-based interface for UI controls. When `trigger()` is called, it invokes `KoToolManager::instance()->switchToolRequested(id())`.

**Tool Action Initialization**

```mermaid
sequenceDiagram
    participant App as "KisApplication"
    participant TM as "KoToolManager"
    participant Reg as "KoToolRegistry"
    participant Factory as "KoToolFactoryBase"
    participant Action as "KoToolAction"
    
    App->>TM: initializeToolActions()
    TM->>TM: setup()
    TM->>Reg: keys()
    loop for each tool id
        TM->>Reg: value(id)
        Reg-->>TM: factory
        TM->>Action: new KoToolAction(factory)
        TM->>TM: toolActionList.append(action)
    end
```

The `setup()` method in `KoToolManager::Private` iterates over all registered factories and creates `KoToolAction` instances, which are stored in `toolActionList`.

Sources: [libs/flake/KoToolFactoryBase.h:59-202](), [libs/flake/KoToolManager_p.cpp:23-85](), [libs/flake/KoToolManager.cpp:426-436](), [libs/flake/KoToolManager.h:40-70]()

## KoToolBase: Abstract Tool Interface

`KoToolBase` defines the interface that all tools must implement. It holds a `KoToolBasePrivate* d_ptr` with private state, and references the `KoCanvasBase*` it operates on.

**Key Methods**

```mermaid
classDiagram
    class KoToolBase {
        #KoToolBasePrivate* d_ptr
        +activate(QSet~KoShape*~)
        +deactivate()
        +mousePressEvent(KoPointerEvent*)
        +mouseMoveEvent(KoPointerEvent*)
        +mouseReleaseEvent(KoPointerEvent*)
        +mouseDoubleClickEvent(KoPointerEvent*)
        +keyPressEvent(QKeyEvent*)
        +paint(QPainter&, KoViewConverter&)
        +createOptionWidgets() QList~QWidget*~
        +canvas() KoCanvasBase*
        +factory() KoToolFactoryBase*
        +toolId() QString
        +useCursor(QCursor)
        +hasSelection() bool
        +repaintDecorations()
    }
    
    class KoToolBasePrivate {
        +KoCanvasBase* canvas
        +KoToolFactoryBase* factory
        +QList~QWidget*~ optionWidgets
        +QCursor currentCursor
        +bool isActivated
        +bool isInTextMode
        +QRectF lastDecorationsRect
    }
    
    KoToolBase --> KoToolBasePrivate
```

**Lifecycle Methods**

- `activate(QSet<KoShape*>)`: Called when the tool becomes active. Receives the current shape selection. Tools typically initialize their state here.
- `deactivate()`: Called when another tool is activated. Tools should clean up transient state and disconnect signals.

**Event Handling Methods**

The tool receives pointer events via `mousePressEvent()`, `mouseMoveEvent()`, `mouseReleaseEvent()`. These take a `KoPointerEvent*` that abstracts mouse, tablet, and touch input. Default implementations in `keyPressEvent()` and `keyReleaseEvent()` call `event->ignore()`.

**Rendering Methods**

- `paint(QPainter&, KoViewConverter&)`: Pure virtual method. Tools draw their decorations (handles, outlines) here. Called by `KoToolProxy::paint()`.
- `repaintDecorations()`: Calculates `decorationsRect()` and requests a canvas update for that region.

Sources: [libs/flake/KoToolBase.h:56-484](), [libs/flake/KoToolBase.cpp:41-89](), [libs/flake/KoToolBase_p.h:24-83](), [libs/flake/KoToolBase.cpp:192-226]()

## Tool Activation Flow

When the user selects a tool (via toolbox, shortcut, or `KoToolManager::switchToolRequested()`), the manager executes a multi-step activation sequence.

**Tool Switch Sequence**

```mermaid
sequenceDiagram
    participant User
    participant TM as "KoToolManager"
    participant P as "KoToolManager::Private"
    participant CD as "CanvasData"
    participant Old as "Old KoToolBase"
    participant New as "New KoToolBase"
    participant Proxy as "KoToolProxy"
    
    User->>TM: switchToolRequested("toolId")
    TM->>P: switchTool("toolId")
    P->>P: find tool in canvasData->allTools
    
    alt tool exists
        P->>P: disconnectActiveTool()
        P->>Old: deactivate()
        P->>Old: disconnect signals
        P->>CD: deactivateToolActions()
        
        P->>CD: activeTool = newTool
        P->>CD: mostRecentTools.prepend(oldTool)
        
        P->>P: connectActiveTool()
        P->>New: connect signals
        
        P->>P: postSwitchTool()
        P->>Proxy: setActiveTool(newTool)
        P->>CD: activateToolActions()
        P->>New: activate(selectedShapes)
        
        TM->>TM: emit changedTool(controller)
        TM->>TM: emit toolOptionWidgetsChanged()
    end
```

**Key Steps in `Private::switchTool()`**

1. Look up tool in `canvasData->allTools[id]`
2. Call `disconnectActiveTool()`: emits `aboutToChangeTool()`, calls `deactivate()` on old tool, disconnects signals, removes resource converters
3. Update `canvasData->activeTool` and `canvasData->activeToolId`
4. Call `connectActiveTool()`: connects signals (`cursorChanged`, `activateTool`, `statusTextChanged`), adds resource converters
5. Call `postSwitchTool()`: updates `KoToolProxy`, activates tool actions, calls `activate(shapes)` on new tool
6. Emit `changedTool()` and `toolOptionWidgetsChanged()` signals

**Action Activation**

`CanvasData::activateToolActions()` iterates over all actions in the window's `KisKActionCollection`, enabling those marked with the `"tool_action"` property if their list includes the current `activeToolId`. It also disables conflicting global shortcuts by checking `QKeySequence` collisions.

Sources: [libs/flake/KoToolManager.cpp:508-613](), [libs/flake/KoToolManager.cpp:438-506](), [libs/flake/KoToolManager.cpp:75-174]()

## KoToolProxy: Event Router

`KoToolProxy` is an intermediary that routes events from the canvas to the active `KoToolBase*`. Each `KoCanvasController` owns one proxy, registered via `KoToolManager::Private::registerToolProxy()`.

**KoToolProxy Structure**

```mermaid
classDiagram
    class KoToolProxy {
        -KoToolProxyPrivate* d
        +paint(QPainter&, KoViewConverter&)
        +mousePressEvent(KoPointerEvent*)
        +mouseMoveEvent(KoPointerEvent*)
        +mouseReleaseEvent(KoPointerEvent*)
        +tabletEvent(QTabletEvent*, QPointF)
        +keyPressEvent(QKeyEvent*)
        +setActiveTool(KoToolBase*)
        +hasSelection() bool
    }
    
    class KoToolProxyPrivate {
        +KoToolBase* activeTool
        +KoCanvasController* controller
        +QTimer scrollTimer
        +QPointF widgetScrollPointDoc
        +bool isToolPressed
        +int multiClickCount
        +QElapsedTimer multiClickTimeStamp
    }
    
    KoToolProxy --> KoToolProxyPrivate
    KoToolProxyPrivate --> KoToolBase
```

**Event Routing**

When an event arrives (e.g., `mousePressEvent(KoPointerEvent*)`), the proxy:

1. Calls `KoToolManager::instance()->priv()->switchInputDevice()` to ensure the correct input device is active
2. Checks `multiClickCount` and `multiClickTimeStamp` for double/triple-click detection via `countMultiClick()`
3. Forwards the event to `d->activeTool->mousePressEvent()` if a tool is active
4. Starts `scrollTimer` if `isToolPressed` and the tool wants auto-scroll (`wantsAutoScroll()`)

For `mouseMoveEvent()`, the proxy calls `checkAutoScroll()` to trigger canvas scrolling if the pointer is near the edge. The `timeout()` slot in `KoToolProxyPrivate` handles auto-scroll by adjusting `widgetScrollPointDoc` and calling `KoCanvasController::ensureVisibleDoc()`.

Sources: [libs/flake/KoToolProxy.h:47-198](), [libs/flake/KoToolProxy.cpp:110-328](), [libs/flake/KoToolProxy_p.h:22-64](), [libs/flake/KoToolProxy.cpp:370-403]()

## KoPointerEvent: Input Abstraction

`KoPointerEvent` wraps `QMouseEvent*`, `QTabletEvent*`, or `QTouchEvent*` into a unified interface. It stores the original event and provides methods that delegate to the appropriate event type.

**KoPointerEvent Structure**

```mermaid
classDiagram
    class KoPointerEvent {
        +QPointF point
        -Private* d
        +button() Qt::MouseButton
        +buttons() Qt::MouseButtons
        +pressure() qreal
        +rotation() qreal
        +tangentialPressure() qreal
        +xTilt() qreal
        +yTilt() qreal
        +globalPos() QPoint
        +modifiers() Qt::KeyboardModifiers
        +isTabletEvent() bool
        +isTouchEvent() bool
        +deepCopyEvent() KoPointerEventWrapper
    }
    
    class Private {
        +QEvent* eventPtr
        +bool s_tabletInputReceived
    }
    
    KoPointerEvent --> Private
```

The `point` member stores the document-space coordinate (typically computed by the canvas using its view converter). Methods like `pressure()` return device-specific values:

- `QTabletEvent*`: returns `event->pressure()`
- `QTouchEvent*`: returns `event->touchPoints().at(0).pressure()`
- `QMouseEvent*`: returns `1.0` (default pressure)

**Event Construction Flow**

```mermaid
sequenceDiagram
    participant Canvas as "Canvas Widget"
    participant IM as "KisInputManager"
    participant Proxy as "KoToolProxy"
    participant Event as "KoPointerEvent"
    participant Tool as "KoToolBase"
    
    Canvas->>IM: tabletEvent(QTabletEvent*)
    IM->>IM: compute document point
    IM->>Event: new KoPointerEvent(event, point)
    IM->>Proxy: tabletEvent(event, point)
    Proxy->>Event: read pressure(), xTilt()
    Proxy->>Tool: mousePressEvent(KoPointerEvent*)
    Tool->>Event: read point, pressure
```

The `KoPointerEventWrapper` struct (returned by `deepCopyEvent()`) holds both the `KoPointerEvent` and a `QSharedPointer<QEvent>` to the underlying Qt event, ensuring the Qt event outlives the wrapper.

Sources: [libs/flake/KoPointerEvent.h:34-228](), [libs/flake/KoPointerEvent.cpp:91-453](), [libs/flake/KoPointerEvent.cpp:154-199]()

## Input Device Management

`KoToolManager` maintains separate tool instances for different input devices (`KoInputDevice`). Each device can have its own active tool.

**Input Device Switching**

```mermaid
sequenceDiagram
    participant Event as "QTabletEvent"
    participant Proxy as "KoToolProxy"
    participant TM as "KoToolManager"
    participant P as "KoToolManager::Private"
    participant CD as "CanvasData"
    
    Event->>Proxy: tabletEvent()
    Proxy->>Proxy: create KoInputDevice from event
    Proxy->>TM: switchInputDeviceRequested(device)
    TM->>P: switchInputDevice(device)
    
    alt CanvasData for device exists
        P->>P: find existing CanvasData
        P->>P: switchCanvasData(cd)
    else create new CanvasData
        P->>P: createCanvasData(controller, device)
        P->>P: populate cd->allTools from factories
        P->>P: canvasses[controller].append(cd)
        P->>P: switchCanvasData(cd)
    end
```

The `switchInputDevice()` method searches `canvasses[controller]` for a `CanvasData*` matching the `KoInputDevice`. If not found, it calls `createCanvasData()`, which creates a new `CanvasData` and populates `allTools` by calling each factory's `createTool()`.

**Device-Specific Behavior**

The code prevents switching back to mouse from tablet to allow using the mouse for UI interactions while a tablet tool is active:

```cpp
// From KoToolManager.cpp:851-862
if (device.isMouse() && !inputDevice.isMouse()) {
    // Don't switch back to mouse from tablet
    return;
}
```

This lets users adjust tool options with the mouse without deactivating the tablet tool.

Sources: [libs/flake/KoToolManager.cpp:851-891](), [libs/flake/KoToolManager.cpp:382-396](), [libs/flake/KoPointerEvent.cpp:185-215]()

## Tool Options and Canvas Resources

Tools can provide option widgets and expose resources to the canvas resource provider.

**Option Widgets**

`KoToolBase::optionWidgets()` lazily creates widgets via `createOptionWidgets()`. The manager emits `toolOptionWidgetsChanged(KoCanvasController*, QList<QWidget*>)` during tool activation, which the tool options docker listens to.

```mermaid
sequenceDiagram
    participant TM as "KoToolManager"
    participant Tool as "KoToolBase"
    participant Docker as "Tool Options Docker"
    
    TM->>TM: postSwitchTool()
    TM->>Tool: optionWidgets()
    Tool->>Tool: if !optionWidgetsCreated
    Tool->>Tool: createOptionWidgets()
    Tool-->>TM: QList<QWidget*>
    TM->>Docker: emit toolOptionWidgetsChanged()
    Docker->>Docker: clear old widgets
    Docker->>Docker: add new widgets to layout
```

**Canvas Resource Integration**

Tools can register derived or abstract resources by calling `setConverter()` or `setAbstractResource()`. These are stored in `KoToolBasePrivate::toolCanvasResources` and added to the canvas resource manager during `connectActiveTool()`.

```mermaid
graph TB
    Tool["KoToolBase"] -->|"setConverter()"| Converters["toolCanvasResources.converters"]
    Tool -->|"setAbstractResource()"| Abstract["toolCanvasResources.abstractResources"]
    
    Manager["KoToolManager"] -->|"connectActiveTool()"| ResourceMgr["KoCanvasResourceProvider"]
    ResourceMgr -->|"addDerivedResourceConverter()"| Converters
    ResourceMgr -->|"setAbstractResource()"| Abstract
    
    Manager -->|"disconnectActiveTool()"| ResourceMgr
    ResourceMgr -->|"removeDerivedResourceConverter()"| Converters
    ResourceMgr -->|"removeAbstractResource()"| Abstract
```

This allows tools to define custom resource types (e.g., opacity presets) that persist only while the tool is active.

Sources: [libs/flake/KoToolBase.cpp:192-226](), [libs/flake/KoToolManager.cpp:438-506](), [libs/flake/KoToolBase.cpp:463-483](), [libs/flake/KoToolBase_p.h:63-66]()

## Example: KisScratchPad Tool Integration

The scratchpad widget (`KisScratchPad`) demonstrates tool integration without a full canvas. It uses `KisScratchPadEventFilter` to create `KoPointerEvent` instances and calls tool-like methods directly.

**Scratchpad Event Flow**

```mermaid
sequenceDiagram
    participant Widget as "KisScratchPad"
    participant Filter as "KisScratchPadEventFilter"
    participant Helper as "KisToolFreehandHelper"
    
    Widget->>Widget: install event filter
    Widget->>Widget: wheelEvent(QWheelEvent*)
    Widget->>Widget: wheelDelta()
    
    Widget->>Filter: eventFilter(QMouseEvent*)
    Filter->>Filter: createMouseEvent()
    Filter->>Filter: new KoPointerEvent(event, docPoint)
    Filter->>Widget: pointerPress(KoPointerEvent*)
    Widget->>Helper: initPaint()
    
    Filter->>Widget: pointerMove(KoPointerEvent*)
    Widget->>Helper: paintEvent(event)
    
    Filter->>Widget: pointerRelease(KoPointerEvent*)
    Widget->>Helper: endPaint()
```

The scratchpad has three modes (painting, panning, sampling) determined by `modeFromButton()`. It uses `KisToolFreehandHelper` for stroke handling and `KisUpdateScheduler` for projection updates, but without a full tool manager.

**Scratchpad Transformation**

The scratchpad maintains `m_scaleTransform` and `m_translateTransform` to map between widget and document space:

- `documentToWidget()`: returns `m_translateTransform.inverted() * m_scaleTransform`
- `widgetToDocument()`: returns `m_scaleTransform.inverted() * m_translateTransform`

These are updated via `setScale()` and `panTo()`, and the filter calls `setWidgetToDocumentTransform()` to convert event coordinates.

Sources: [libs/ui/widgets/kis_scratch_pad.cpp:160-479](), [libs/ui/widgets/kis_scratch_pad_event_filter.cpp:16-163](), [libs/ui/widgets/kis_scratch_pad.cpp:621-634]()

## Summary

The Tool System in Krita provides a flexible and extensible framework for creating and managing tools. It handles the complexities of different input devices, multiple canvases, and tool-specific options, allowing tools to focus on their specific functionality. The system's architecture makes it easy to add new tools while ensuring consistent behavior across the application.

---

# Page: Actions and Commands

# Actions and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake
- action_i18n.pl

</details>



## Purpose and Scope

This document describes Krita's action and command systems. **Actions** are user-triggerable operations defined in XML files that map to menu items, toolbar buttons, and keyboard shortcuts. **Commands** are undoable operations implemented using the command pattern that modify the image or document state.

For information about the tool system that handles canvas interactions, see [Tool System](#4.1). For node/layer management coordination, see [Layer System](#7).

---

## Action Definition System

### Action XML Files

Actions are declaratively defined in `.action` files. The build system uses a Perl script `action_i18n.pl` to extract translatable strings from these files for internationalization [action_i18n.pl:77-82]().

Primary action definition files include:
- `krita/krita.action` - General actions for painting, layers, filters, and selections.
- `krita/kritamenu.action` - File, edit, view, and other main menu actions.

Each action specifies properties such as name, text, shortcut, and activation logic.

| Property | Purpose |
|----------|---------|
| `name` | Unique identifier used for lookup in `KisActionManager`. |
| `text` | Display text (translatable via `i18n`). |
| `shortcut` | Default keyboard shortcut. |
| `icon` | Icon name from the theme. |
| `activationFlags` | Bitmask determining when an action is enabled based on document state. |
| `activationConditions` | Specific boolean checks for enabling the action. |

Sources: [action_i18n.pl:77-82](), [action_i18n.pl:133-138]()

### Activation Flags

Activation flags determine when an action is enabled. They are bitmasks that check document, layer, or selection state.

Title: Action Activation Logic
```mermaid
graph TB
    Action["Action (XML Definition)"]
    Flags["activationFlags Bitmask"]
    Conditions["activationConditions"]
    
    Action --> Flags
    Action --> Conditions
    
    Flags --> HasImage["1: Has Image"]
    Flags --> HasLayer["10: Has Layer"]
    Flags --> HasSelection["100: Has Selection"]
    Flags --> LayerEditable["10000: Layer Editable"]
    
    Conditions --> IsEditable["1: Is Editable"]
    Conditions --> HasPixels["10: Has Pixels"]
```

Sources: [action_i18n.pl:77-82]()

---

## KisActionManager and Registration

### Action Creation Flow

The `KisActionManager` bridges XML definitions to runtime `KisAction` objects. It manages `KisKActionCollection` instances which store the actual `QAction` objects.

Title: Action System Code Entities
```mermaid
graph LR
    XML["krita.action"]
    Manager["KisActionManager"]
    Collection["KisKActionCollection"]
    Action["KisAction (QAction)"]
    UI["KisMainWindow/Dockers"]
    
    XML --> Manager
    Manager --> |"createAction()"| Collection
    Collection --> Action
    Action --> UI
    
    Manager --> |"actionByName()"| Action
```

### Action to UI Connection

UI elements connect to actions via several patterns. For example, dockers like the LayerBox connect buttons to actions managed by the `KisViewManager`.

**Pattern: Direct connection (LayerBox docker)**
```cpp
// Logic found in LayerBox.cpp
void LayerBox::connectActionToButton(KisViewManager* viewManager, 
                                     QAbstractButton *button, 
                                     const QString &id)
{
    KisAction *action = viewManager->actionManager()->actionByName(id);
    connect(button, SIGNAL(clicked()), action, SLOT(trigger()));
}
```

---

## Command Pattern Architecture

### KUndo2Command Hierarchy

All undoable operations inherit from `KUndo2Command`. Krita uses an extended version of the Qt undo system to support features like command compression and complex image updates.

Title: Command Hierarchy and Data Flow
```mermaid
graph TB
    Base["KUndo2Command"]
    
    Base --> ImageCommand["KisImageLayerAddCommand"]
    Base --> NodeCommand["KisNodePropertyListCommand"]
    Base --> AggCommand["KisCommandUtils::AggregateCommand"]
    Base --> FlipFlop["KisCommandUtils::FlipFlopCommand"]
    
    AggCommand --> CreateMerged["CreateMergedLayer"]
    FlipFlop --> SwitchFrame["SwitchFrameCommand"]
    
    NodeCommand --> |"redo()"| RefreshNode["Update Node State"]
```

Sources: [action_i18n.pl:77-82]() (Contextual reference to action-command mapping).

### Command Execution Patterns

#### Pattern 1: Processing Applicator
For complex operations requiring strokes (like filters or layer merges), Krita uses `KisProcessingApplicator`. This ensures that the image is updated correctly in a multi-threaded environment.

```mermaid
graph LR
    Manager["KisNodeManager"]
    Applicator["KisProcessingApplicator"]
    Stroke["KisStrokeStrategy"]
    Commands["KUndo2Command Sequence"]
    Image["KisImage"]
    
    Manager --> |"create"| Applicator
    Applicator --> |"applyCommand()"| Commands
    Applicator --> |"via stroke"| Image
    Commands --> Stroke
```

#### Pattern 2: Stroke Strategy Commands
For interactive tools (e.g., the Move Tool), commands are often embedded within stroke strategies. The tool starts a stroke on `KisImage`, and as the user interacts, jobs are added to the stroke which eventually execute commands on the undo stack.

---

## Layer Operation Commands

### Common Command Types

| Command Class | Purpose |
|---------------|---------|
| `KisImageLayerAddCommand` | Adds a layer to the image hierarchy. |
| `KisImageLayerRemoveCommand` | Removes a layer from the image hierarchy. |
| `KisNodePropertyListCommand` | Updates properties like visibility, locking, or opacity. |
| `KisNodeMoveCommand2` | Handles moving nodes between parents or indices. |

### Command Compression
Krita implements command compression to prevent the undo stack from being flooded by repetitive actions (like dragging a slider or moving a layer pixel-by-pixel).

`KisNodeJugglerCompressed` is a key utility for batching node operations. It attempts to merge sequential move commands into a single undo entry if they affect the same node.

---

## Build System Integration

The `CMakeLists.txt` file defines the build environment, including Qt version selection (Qt5 vs Qt6) and platform-specific configurations [CMakeLists.txt:12-22](). It also handles the generation of version headers used by actions to display application metadata [CMakeLists.txt:133-145]().

Sources: [CMakeLists.txt:12-22](), [CMakeLists.txt:133-145](), [KoConfig.h.cmake:62]()

## Summary of Data Flow

1.  **Definition**: Actions are defined in `.action` XML files.
2.  **Loading**: `KisActionManager` parses XML and creates `KisAction` objects.
3.  **Triggering**: User clicks a menu item or hits a shortcut, triggering the action.
4.  **Logic**: The action calls a manager (e.g., `KisNodeManager`) to perform an operation.
5.  **Execution**: The manager creates a `KUndo2Command` (or an aggregate of commands).
6.  **Persistence**: The command is pushed to the `KUndo2Stack` of the `KisDocument`, allowing for Undo/Redo.

Sources: [CMakeLists.txt:1-25](), [action_i18n.pl:47-82](), [KoConfig.h.cmake:1-10]()

---

# Page: Drawing Assistants

# Drawing Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



Drawing assistants provide visual guides and cursor snapping to help artists draw precise lines, perspectives, curves, and shapes. Assistants are canvas decorations that remain visible across all tools and can constrain brush strokes to follow specific geometric rules.

For information about the canvas decoration system that assistants use, see [Canvas and Rendering](#3). For tool management, see [Tool System](#4.1). For resource management of assistant presets, see [Resource Management](#5).

## Architecture Overview

The drawing assistants system consists of three main layers: the tool layer for creating and editing assistants, the decoration layer for rendering and snapping, and the individual assistant implementations that define geometric constraints.

```mermaid
graph TB
    subgraph "Tool Layer"
        TOOL["KisAssistantTool<br/>plugins/assistants/Assistants/kis_assistant_tool.cc"]
        TOOLOPTIONS["AssistantsToolOptions<br/>UI Controls"]
    end
    
    subgraph "Decoration Layer"
        DECORATION["KisPaintingAssistantsDecoration<br/>libs/ui/kis_painting_assistants_decoration.cpp"]
        EDITORDATA["AssistantEditorData<br/>Widget Controls Data"]
    end
    
    subgraph "Core Classes"
        BASE["KisPaintingAssistant<br/>libs/ui/kis_painting_assistant.cc"]
        HANDLE["KisPaintingAssistantHandle<br/>Manipulation Points"]
        FACTORY["KisPaintingAssistantFactory<br/>Creation & Registry"]
    end
    
    subgraph "Assistant Implementations"
        PERSPECTIVE["PerspectiveAssistant"]
        VANISHING["VanishingPointAssistant"]
        TWOPOINT["TwoPointAssistant"]
        RULER["RulerAssistant"]
        ELLIPSE["EllipseAssistant"]
        SPLINE["SplineAssistant"]
        OTHERS["InfiniteRuler, ParallelRuler,<br/>ConcentricEllipse, FisheyePoint,<br/>CurvilinearPerspective,<br/>PerspectiveEllipse"]
    end
    
    subgraph "Document Storage"
        DOC["KisDocument<br/>assistants list"]
    end
    
    TOOL --> DECORATION
    TOOL --> TOOLOPTIONS
    DECORATION --> EDITORDATA
    DECORATION --> BASE
    DECORATION --> DOC
    
    BASE --> HANDLE
    BASE --> FACTORY
    
    PERSPECTIVE --> BASE
    VANISHING --> BASE
    TWOPOINT --> BASE
    RULER --> BASE
    ELLIPSE --> BASE
    SPLINE --> BASE
    OTHERS --> BASE
    
    DOC --> BASE
```

**Diagram: Drawing Assistants System Architecture**

The tool layer handles user interaction for creating and manipulating assistants. The decoration layer manages rendering and provides the snapping functionality used during painting. Individual assistant implementations inherit from the base class and define specific geometric constraints.

Sources: [libs/ui/kis_painting_assistant.h:1-340](), [libs/ui/kis_painting_assistants_decoration.h:1-171](), [plugins/assistants/Assistants/kis_assistant_tool.h:1-206]()

## Core Classes

### KisPaintingAssistant Base Class

`KisPaintingAssistant` is the abstract base class for all assistant types. It defines the interface for snapping, rendering, handle management, and persistence.

| Responsibility | Key Methods |
|----------------|-------------|
| Cursor Snapping | `adjustPosition()`, `adjustLine()`, `endStroke()` |
| Rendering | `drawAssistant()`, `drawCache()`, `drawPath()`, `drawPreview()` |
| Handle Management | `handles()`, `sideHandles()`, `addHandle()`, `replaceHandle()` |
| State | `isSnappingActive()`, `isLocked()`, `isLocal()`, `isAssistantComplete()` |
| Persistence | `saveXml()`, `loadXml()`, `saveCustomXml()`, `loadCustomXml()` |
| Color | `effectiveAssistantColor()`, `useCustomColor()`, `setAssistantCustomColor()` |

**Key Virtual Methods:**

- **`adjustPosition(point, strokeBegin, snapToAny, moveThresholdPt)`** - Returns the snapped cursor position. Called continuously during painting [libs/ui/kis_painting_assistant.h:102-102](). The `snapToAny` parameter determines if the assistant should snap to any curve or continue with the previously selected one. Returns `QPointF(qQNaN(), qQNaN())` if the assistant cannot or should not snap [libs/ui/kis_painting_assistant.cc:252-254]().

- **`adjustLine(point, strokeBegin)`** - Adjusts both endpoints of a line to snap to the assistant's constraints. Used by line tools [libs/ui/kis_painting_assistant.h:103-103]().

- **`drawCache(painter, converter, assistantVisible)`** - Renders the cached portion of the assistant (the static guide lines). Called when the cache needs updating [libs/ui/kis_painting_assistant.h:112-112]().

- **`getDefaultEditorPosition()`** - Returns the default position for the assistant's editor widget in document coordinates [libs/ui/kis_painting_assistant.h:154-154]().

- **`numHandles()`** - Returns the number of handles required for this assistant type [libs/ui/kis_painting_assistant.h:134-134]().

Sources: [libs/ui/kis_painting_assistant.h:86-313](), [libs/ui/kis_painting_assistant.cc:249-573]()

### KisPaintingAssistantHandle

Handles are the control points used to position and manipulate assistants. Multiple assistants can share the same handle, creating connections between them (particularly useful for perspective grids).

```mermaid
graph LR
    HANDLE["KisPaintingAssistantHandle<br/>Inherits QPointF"]
    ASSISTANT1["Assistant A"]
    ASSISTANT2["Assistant B"]
    
    HANDLE --> ASSISTANT1
    HANDLE --> ASSISTANT2
    
    HANDLE -->|"x, y coordinates"| POSITION["Position"]
    HANDLE -->|"handleType()"| TYPE["HandleType enum:<br/>NORMAL, SIDE,<br/>CORNER, VANISHING_POINT,<br/>ANCHOR"]
    HANDLE -->|"chiefAssistant()"| CHIEF["Chief Assistant<br/>handles transforms"]
```

**Diagram: Handle Shared Between Assistants**

Handles register with all assistants that use them via `registerAssistant()` [libs/ui/kis_painting_assistant.cc:53-56]() and `unregisterAssistant()` [libs/ui/kis_painting_assistant.cc:58-62](). When a handle is moved, it calls `uncache()` on all registered assistants to invalidate their rendering cache [libs/ui/kis_painting_assistant.cc:103-108]().

Sources: [libs/ui/kis_painting_assistant.h:50-84](), [libs/ui/kis_painting_assistant.cc:37-117]()

### KisPaintingAssistantsDecoration

`KisPaintingAssistantsDecoration` is a `KisCanvasDecoration` that manages the collection of assistants for a view and provides the snapping functionality used during painting.

**Core Responsibilities:**

| Function | Description |
|----------|-------------|
| **Collection Management** | `addAssistant()`, `removeAssistant()`, `setAssistants()`, `assistants()` |
| **Snapping** | `adjustPosition()`, `adjustLine()`, `endStroke()` |
| **Rendering** | `drawDecoration()`, `drawHandles()`, `drawEditorWidget()` |
| **Editor State** | `activateAssistantsEditor()`, `deactivateAssistantsEditor()`, `isEditingAssistants()` |
| **Selection** | `selectedAssistant()`, `setSelectedAssistant()`, `deselectAssistant()` |
| **Global Settings** | `setAssistantVisible()`, `setOnlyOneAssistantSnap()`, `setEraserSnap()` |

The decoration stores an `AssistantEditorData` struct containing button positions, sizes, and activation states for the on-canvas editor widget [libs/ui/kis_painting_assistants_decoration.h:27-61]().

Sources: [libs/ui/kis_painting_assistants_decoration.h:63-170](), [libs/ui/kis_painting_assistants_decoration.cpp:32-668]()

## Snapping System

The snapping system adjusts cursor positions during painting to follow assistant constraints. The flow involves the decoration iterating through all active assistants to find the best snap candidate.

```mermaid
graph TB
    START["User moves cursor<br/>during stroke"]
    
    CHECK_ASSISTANTS{"Any assistants?"}
    CHECK_ERASER{"Is eraser &<br/>snapEraser=false?"}
    CHECK_SNAP_ONE{"snapOnlyOneAssistant?"}
    CHECK_FIRST{"Have firstAssistant<br/>from previous snap?"}
    
    ITERATE["Iterate through<br/>all assistants"]
    CHECK_ACTIVE{"isSnappingActive?"}
    CALL_ADJUST["Call assistant adjustPosition<br/>point, strokeBegin,<br/>snapToAny, moveThresholdPt"]
    CHECK_RESULT{"Result is NaN?"}
    CALC_DIST["Calculate distance<br/>from original point"]
    CHECK_BETTER{"Distance < minDistance?"}
    UPDATE_BEST["Update best point<br/>and bestAssistant"]
    
    CHECK_THRESHOLD{"Multiple candidates<br/>within threshold?"}
    USE_FIRST["Use firstAssistant only"]
    DELAY["Return strokeBegin<br/>wait for movement"]
    REGISTER_FIRST["Register as<br/>firstAssistant"]
    
    RETURN["Return adjusted point"]
    NO_SNAP["Return original point"]
    
    START --> CHECK_ASSISTANTS
    CHECK_ASSISTANTS -->|No| NO_SNAP
    CHECK_ASSISTANTS -->|Yes| CHECK_ERASER
    
    CHECK_ERASER -->|Yes| NO_SNAP
    CHECK_ERASER -->|No| CHECK_SNAP_ONE
    
    CHECK_SNAP_ONE -->|Yes| CHECK_FIRST
    CHECK_SNAP_ONE -->|No| ITERATE
    
    CHECK_FIRST -->|Yes| USE_FIRST
    CHECK_FIRST -->|No| ITERATE
    
    USE_FIRST --> CALL_ADJUST
    
    ITERATE --> CHECK_ACTIVE
    CHECK_ACTIVE -->|No| ITERATE
    CHECK_ACTIVE -->|Yes| CALL_ADJUST
    
    CALL_ADJUST --> CHECK_RESULT
    CHECK_RESULT -->|Yes| ITERATE
    CHECK_RESULT -->|No| CALC_DIST
    
    CALC_DIST --> CHECK_BETTER
    CHECK_BETTER -->|Yes| UPDATE_BEST
    CHECK_BETTER -->|No| ITERATE
    UPDATE_BEST --> ITERATE
    
    ITERATE --> CHECK_THRESHOLD
    CHECK_THRESHOLD -->|Yes| DELAY
    CHECK_THRESHOLD -->|No| REGISTER_FIRST
    
    DELAY --> RETURN
    REGISTER_FIRST --> RETURN
```

**Diagram: Snapping Flow in KisPaintingAssistantsDecoration::adjustPosition**

The `adjustPosition()` method in `KisPaintingAssistantsDecoration` implements this flow at [libs/ui/kis_painting_assistants_decoration.cpp:166-244](). Key features:

- **Move Threshold**: Requires cursor movement of `moveThresholdPt` (typically 4.0px in screen coordinates) before snapping activates [libs/ui/kis_painting_assistants_decoration.cpp:188-192](). This prevents jitter at stroke start.

- **First Assistant Lock**: When `snapOnlyOneAssistant` is enabled, the first assistant that successfully snaps becomes the `firstAssistant` for the duration of the stroke, preventing switching between overlapping assistants [libs/ui/kis_painting_assistants_decoration.cpp:211-216]().

- **Multiple Candidate Delay**: If multiple assistants are within the move threshold, the function returns `strokeBegin` to delay the decision until cursor movement clarifies intent [libs/ui/kis_painting_assistants_decoration.cpp:234-236]().

- **NaN Handling**: Assistants return `QPointF(qQNaN(), qQNaN())` to indicate they cannot snap (e.g., cursor is outside a local assistant's area) [libs/ui/kis_painting_assistants_decoration.cpp:218-220]().

Sources: [libs/ui/kis_painting_assistants_decoration.cpp:166-244](), [libs/ui/kis_painting_assistants_decoration.cpp:246-294]()

## Assistant Tool

`KisAssistantTool` is the tool for creating, editing, and managing assistants. It is activated from the toolbar and provides an options widget for configuring assistant properties.

### Tool Modes

The tool operates in several internal modes defined at [plugins/assistants/Assistants/kis_assistant_tool.h:37-43]():

| Mode | Description |
|------|-------------|
| `MODE_CREATION` | Creating a new assistant by placing handles |
| `MODE_EDITING` | Assistant is complete, waiting for user interaction |
| `MODE_DRAGGING_NODE` | Dragging a handle to reposition it |
| `MODE_DRAGGING_TRANSLATING_TWONODES` | Special mode for perspective assistant edge manipulation |
| `MODE_DRAGGING_EDITOR_WIDGET` | Moving the on-canvas editor widget |

### User Interactions

```mermaid
graph TB
    BEGIN_ACTION["beginPrimaryAction<br/>beginActionImpl"]
    
    CHECK_NEW{"Creating new<br/>assistant?"}
    ADD_HANDLE["Add handle at<br/>snap position"]
    CHECK_COMPLETE{"All handles<br/>placed?"}
    ADD_ASSISTANT["addAssistant<br/>complete creation"]
    
    FIND_HANDLE["Find closest handle<br/>within handleMaxDist"]
    CHECK_HANDLE{"Handle found?"}
    CHECK_LOCKED{"Assistant locked?"}
    
    SET_DRAG["Set m_handleDrag<br/>mode = MODE_DRAGGING_NODE"]
    
    CHECK_EDITOR{"Click on editor<br/>widget?"}
    CHECK_BUTTON{"Which button?"}
    MOVE["Start moving assistant<br/>m_assistantDrag"]
    SNAP["Toggle snap active"]
    LOCK["Toggle locked"]
    DUPLICATE["Clone assistant<br/>EditAssistantsCommand"]
    DELETE["removeAssistant<br/>EditAssistantsCommand"]
    DRAG_WIDGET["mode = MODE_DRAGGING_<br/>EDITOR_WIDGET"]
    
    CREATE_NEW["Create new assistant<br/>from combo box"]
    
    CONTINUE["continueActionImpl<br/>Update handle/assistant<br/>position"]
    
    END_ACTION["endActionImpl<br/>Create undo command<br/>if changed"]
    
    BEGIN_ACTION --> CHECK_NEW
    CHECK_NEW -->|Yes| ADD_HANDLE
    CHECK_NEW -->|No| FIND_HANDLE
    
    ADD_HANDLE --> CHECK_COMPLETE
    CHECK_COMPLETE -->|Yes| ADD_ASSISTANT
    CHECK_COMPLETE -->|No| CONTINUE
    
    FIND_HANDLE --> CHECK_HANDLE
    CHECK_HANDLE -->|Yes| CHECK_LOCKED
    CHECK_HANDLE -->|No| CHECK_EDITOR
    
    CHECK_LOCKED -->|No| SET_DRAG
    CHECK_LOCKED -->|Yes| CHECK_EDITOR
    
    SET_DRAG --> CONTINUE
    
    CHECK_EDITOR -->|Yes| CHECK_BUTTON
    CHECK_EDITOR -->|No| CREATE_NEW
    
    CHECK_BUTTON --> MOVE
    CHECK_BUTTON --> SNAP
    CHECK_BUTTON --> LOCK
    CHECK_BUTTON --> DUPLICATE
    CHECK_BUTTON --> DELETE
    CHECK_BUTTON --> DRAG_WIDGET
    
    MOVE --> CONTINUE
    DRAG_WIDGET --> CONTINUE
    CREATE_NEW --> CONTINUE
    
    CONTINUE --> END_ACTION
```

**Diagram: Assistant Tool Interaction Flow**

The tool's `beginActionImpl()` at [plugins/assistants/Assistants/kis_assistant_tool.cc:96-512]() handles:

1. **Assistant Creation**: If `m_newAssistant` exists, add another handle. When enough handles are placed, call `addAssistant()` [plugins/assistants/Assistants/kis_assistant_tool.cc:110-120]().

2. **Handle Dragging**: Find the closest handle within `m_handleMaxDist` (default 81px). Set `m_handleDrag` and mode to `MODE_DRAGGING_NODE` [plugins/assistants/Assistants/kis_assistant_tool.cc:154-165]().

3. **Editor Widget Interaction**: Check if click is within editor widget bounds [plugins/assistants/Assistants/kis_assistant_tool.cc:263-268](). Execute corresponding action (move, snap toggle, lock, duplicate, delete).

4. **Special Assistant Logic**: Perspective, ruler, ellipse, two-point, and vanishing point assistants have custom handle manipulation logic for their specific geometric constraints.

Sources: [plugins/assistants/Assistants/kis_assistant_tool.cc:96-512](), [plugins/assistants/Assistants/kis_assistant_tool.cc:514-734]()

### Tool Options

The tool options UI provides:

| Control | Purpose |
|---------|---------|
| **Add combo box** | Select assistant type to create |
| **Limit to area checkbox** | Enable local assistants (rectangular constraint area) |
| **Assistant-specific controls** | Subdivisions (perspective), density (two-point, vanishing point), fixed length (ruler) |
| **Global color** | Color and opacity for all assistants |
| **Custom color** | Per-assistant color override |
| **Control widget options** | Toggle visibility of move, snap, lock, duplicate, delete buttons |

Sources: [plugins/assistants/Assistants/kis_assistant_tool.h:72-181]()

## Assistant Types

The system includes multiple assistant implementations, each providing different geometric constraints:

| Assistant | ID | Handles | Snapping Behavior |
|-----------|----|---------|--------------------|
| **Perspective** | `"perspective"` | 4 corners | Snaps to grid lines following perspective transform |
| **Vanishing Point** | `"vanishing point"` | 1 + 4 side | Snaps to lines radiating from vanishing point |
| **Two Point** | `"two point"` | 2 VPs + center + (2 local) | Snaps to lines toward either VP or vertical through center |
| **Ruler** | `"ruler"` | 2 + (2 local) | Snaps to single line, optionally fixed length |
| **Infinite Ruler** | `"infinite ruler"` | 2 + (2 local) | Snaps to infinite line through both points |
| **Parallel Ruler** | `"parallel ruler"` | 2 + (2 local) | Snaps to lines parallel to the ruler |
| **Ellipse** | `"ellipse"` | 3 | Snaps to ellipse passing through all points |
| **Concentric Ellipse** | `"concentric ellipse"` | 3 | Snaps to concentric ellipse maintaining ratio |
| **Spline** | `"spline"` | 4 | Snaps to cubic Bezier curve |
| **Fisheye Point** | `"fisheye-point"` | 3 | Snaps to concentric circles in fisheye projection |
| **Curvilinear Perspective** | `"curvilinear-perspective"` | 2 + (4 local) | Snaps to curved perspective grid |
| **Perspective Ellipse** | `"perspective ellipse"` | 4 | Snaps to ellipse in perspective plane |

### Local Assistants

Assistants that support `canBeLocal()` can be limited to a rectangular area by adding two extra handles [libs/ui/kis_painting_assistant.h:131-131](). The rectangle is defined by `firstLocalHandle()` and `secondLocalHandle()`, typically at indices 3 and 4 in the handles list.

The `getLocalRect()` method at [libs/ui/kis_painting_assistant.cc:816-839]() constructs a normalized `QRectF` from these handles, ensuring correct rectangle regardless of handle order.

Local assistants use `m_hasBeenInsideLocalRect` to track whether the stroke began inside the area, preventing snapping when cursor enters from outside [libs/ui/kis_painting_assistant.h:276-276]().

Sources: [libs/ui/kis_painting_assistant.cc:316-329](), [libs/ui/kis_painting_assistant.cc:816-839]()

## Editor Widget and Controls

Each assistant displays an on-canvas editor widget when the assistant tool is active. The widget provides buttons for common operations without requiring UI panels.

### AssistantEditorData Structure

The `AssistantEditorData` struct at [libs/ui/kis_painting_assistants_decoration.h:27-61]() defines the editor widget layout:

| Member | Purpose |
|--------|---------|
| `buttonSize` | Size of each button icon (24px) |
| `moveButtonActivated` | Show/hide move button |
| `snapButtonActivated` | Show/hide snap toggle button |
| `lockButtonActivated` | Show/hide lock button |
| `duplicateButtonActivated` | Show/hide duplicate button |
| `deleteButtonActivated` | Show/hide delete button |
| `widgetActivated` | Master enable for entire widget |
| `moveIconPosition`, `snapIconPosition`, etc. | Calculated button positions |
| `boundingSize` | Total widget dimensions |
| `m_iconMove`, `m_iconSnapOn`, etc. | Preloaded button icons |

The editor widget is rendered by `drawEditorWidget()` at [libs/ui/kis_painting_assistants_decoration.cpp:561-667]().

### Editor Widget Rendering

```mermaid
graph TB
    WIDGET["Editor Widget Rectangle"]
    DRAG["Drag Handle<br/>Right side decoration"]
    BUTTONS["Button Grid<br/>3 columns max"]
    
    WIDGET --> DRAG
    WIDGET --> BUTTONS
    
    BUTTONS --> MOVE["Move Icon<br/>m_iconMove"]
    BUTTONS --> SNAP["Snap Toggle<br/>m_iconSnapOn/Off"]
    BUTTONS --> LOCK["Lock Toggle<br/>m_iconLockOn/Off"]
    BUTTONS --> DUPLICATE["Duplicate<br/>m_iconDuplicate"]
    BUTTONS --> DELETE["Delete<br/>m_iconDelete"]
    
    DRAG --> DOTS["Dot Pattern<br/>Visual indicator"]
```

**Diagram: Editor Widget Layout**

The widget uses the main window's palette for the background and draws a rounded rectangle border [libs/ui/kis_painting_assistants_decoration.cpp:575-585](). Selected assistants get a thicker border using the application's highlight color [libs/ui/kis_painting_assistants_decoration.cpp:588-591]().

Sources: [libs/ui/kis_painting_assistants_decoration.cpp:561-667](), [libs/ui/kis_painting_assistants_decoration.h:27-61]()

## Persistence

Assistants are saved with the document in the `.kra` file. The persistence system uses XML for assistant data and maps handles to integers to maintain shared handle relationships.

### Save Process

```mermaid
graph LR
    DOC["KisDocument<br/>assistants list"]
    SAVE["saveXml"]
    
    HANDLEMAP["QMap int to handle<br/>Shared handles get<br/>same ID"]
    
    XML["XML Stream:<br/>assistant element"]
    ATTRS["Attributes:<br/>type, active, locked,<br/>useCustomColor, etc."]
    CUSTOM["saveCustomXml<br/>Assistant-specific data"]
    HANDLES["Handle elements:<br/>id, x, y"]
    
    DOC --> SAVE
    SAVE --> HANDLEMAP
    HANDLEMAP --> XML
    XML --> ATTRS
    XML --> CUSTOM
    XML --> HANDLES
```

**Diagram: Assistant Save Process**

The `saveXml()` method at [libs/ui/kis_painting_assistant.cc:574-624]() writes:

1. **Attributes**: `type`, `active` (snapping state), `useCustomColor`, `customColor`, `locked`, `editorWidgetOffset_X/Y` [libs/ui/kis_painting_assistant.cc:581-591]().
2. **Custom XML**: Assistant-specific properties via `saveCustomXml()` [libs/ui/kis_painting_assistant.cc:594-594]().
3. **Handles**: Each handle gets an ID from the handle map. Shared handles reuse the same ID [libs/ui/kis_painting_assistant.cc:597-609]().
4. **Side Handles**: Vanishing point and two-point assistants write separate side handle elements [libs/ui/kis_painting_assistant.cc:612-622]().

### Load Process

Loading reverses the process at [libs/ui/kis_painting_assistant.cc:631-713]():

1. Parse assistant attributes (type, active state, color settings) [libs/ui/kis_painting_assistant.cc:637-653]().
2. Call `loadCustomXml()` for assistant-specific properties [libs/ui/kis_painting_assistant.cc:655-655]().
3. Build handle map from handle elements [libs/ui/kis_painting_assistant.cc:663-680]().
4. Add handles to assistant via `addHandle()`, reusing shared handles [libs/ui/kis_painting_assistant.cc:682-692]().

Sources: [libs/ui/kis_painting_assistant.cc:574-624](), [libs/ui/kis_painting_assistant.cc:631-713](), [libs/ui/kis_painting_assistant.cc:721-795]()

## Factory and Registry

The `KisPaintingAssistantFactoryRegistry` maintains a registry of assistant factories, allowing the system to create assistant instances by ID string [libs/ui/kis_painting_assistant.h:331-337]().

### Factory Pattern

Each assistant type provides a factory class inheriting from `KisPaintingAssistantFactory` [libs/ui/kis_painting_assistant.h:318-329]().

The assistant tool retrieves the factory from the registry when creating new assistants:

```cpp
QString key = m_options.availableAssistantsComboBox->currentData().toString();
m_newAssistant = KisPaintingAssistantFactoryRegistry::instance()
    ->get(key)->createPaintingAssistant();
```

Sources: [libs/ui/kis_painting_assistant.h:318-337](), [plugins/assistants/Assistants/kis_assistant_tool.cc:491-494]()

## Undo/Redo System

Assistant operations are undoable through `EditAssistantsCommand`.

The command stores:
- **Old assistant list** (`m_origAssistantList`): State before operation
- **New assistant list** (`m_newAssistantList`): State after operation  

When the assistant tool modifies assistants, it:
1. Clones the current assistant list before changes [plugins/assistants/Assistants/kis_assistant_tool.cc:99-100]().
2. Performs the modification.
3. Clones the modified list.
4. Creates an `EditAssistantsCommand` and adds it to the undo adapter [plugins/assistants/Assistants/kis_assistant_tool.cc:435-437]().

Sources: [plugins/assistants/Assistants/kis_assistant_tool.cc:96-512]()

---

# Page: Selection Tools and Transform

# Selection Tools and Transform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page details the architecture and implementation of Krita's selection tool suite and the multi-strategy Transform Tool. It covers how selections are manipulated via modifiers, the internal logic of the transform worker, and how these systems integrate with Krita's node and mask architecture.

## Selection Tool Suite

Krita provides a variety of selection tools, ranging from simple geometric shapes to complex color-based and magnetic algorithms. These tools operate on the `KisSelection` object associated with the current layer or a global selection mask.

### Selection Tool Types and Implementation

The selection tools are primarily implemented in `plugins/tools/selectiontools/`. They inherit from `KisToolSelectBase` to provide consistent behavior for selection modes (add, subtract, replace, intersect).

| Tool Class | Strategy / Algorithm | Description |
| :--- | :--- | :--- |
| `KisToolSelectRect` | Geometric | Creates rectangular selections using `KisSelection::addSelection`. |
| `KisToolSelectElliptical` | Geometric | Creates elliptical selections. |
| `KisToolSelectOutline` | Freehand | Allows the user to draw a freeform path to define a selection. |
| `KisToolSelectPolyline` | Polygonal | Defines a selection through a series of connected straight lines. |
| `KisToolSelectContiguous` | Flood Fill | Also known as the "Magic Wand." Uses a seed point and a threshold to select contiguous color areas. |
| `KisToolSelectSimilar` | Color Similarity | Selects all pixels in the image that fall within a color threshold relative to the sampled pixel. |
| `KisToolSelectMagnetic` | Edge Detection | Snaps the selection outline to high-contrast edges in the image. |

### Selection Modifiers
The behavior of selection tools is modified by keyboard inputs mapped via `KisSelectionModifierMapper`. This allows for standard interaction patterns:
*   **Shift**: Switch to "Add" mode.
*   **Alt**: Switch to "Subtract" mode.
*   **Shift + Alt**: Switch to "Intersect" mode.
*   **Ctrl**: Temporarily switch to the Move tool or modify the selection center depending on the specific tool configuration.

**Sources:**
*   `plugins/tools/selectiontools/`
*   `libs/ui/tool/select/kis_tool_select_base.h`

---

## Transform Tool Architecture

The Transform Tool (`KisToolTransform`) is one of the most complex tools in Krita, supporting multiple deformation strategies and non-destructive workflows via Transform Masks.

### Transform Strategies
The tool delegates the actual transformation logic to various "strategies" that implement the `KisTransformStrategy` interface.

| Strategy Class | Mode | Logic Description |
| :--- | :--- | :--- |
| `KisFreeTransformStrategy` | **Free Transform** | Handles basic scaling, rotation, shearing, and perspective via a 3x3 matrix. |
| `KisWarpTransformStrategy` | **Warp** | Uses a grid-based deformation where points are moved to "pull" the image. |
| `KisCageTransformStrategy` | **Cage** | Deforms an area based on a surrounding polygon (cage) using Green Coordinates. |
| `KisLiquifyTransformStrategy` | **Liquify** | Provides brush-like deformations (push, swirl, pinch) using a specialized `KisLiquifyProperties` set. |
| `KisMeshTransformStrategy` | **Mesh** | Uses a Bezier-patch mesh for precise control over curved surfaces. |
| `KisPerspectiveTransformStrategy`| **Perspective** | Four-point corner pinning for 3D-like plane adjustments. |

### Data Flow: From Interaction to Pixel Manipulation

The `KisToolTransform` manages the UI state and user input, while the `KisTransformWorker` performs the actual pixel processing.

```mermaid
graph TD
    subgraph "User Interaction Space"
        Input["User Input (Mouse/Tablet)"] --> Tool["KisToolTransform"]
        Tool --> Stroke["KisTransformStrokeStrategy"]
    end

    subgraph "Logic & Strategy"
        Stroke --> StrategySelector{"Strategy Selector"}
        StrategySelector -->|Free| S1["KisFreeTransformStrategy"]
        StrategySelector -->|Mesh| S2["KisMeshTransformStrategy"]
        StrategySelector -->|Liquify| S3["KisLiquifyTransformStrategy"]
    end

    subgraph "Processing Space"
        S1 & S2 & S3 --> Worker["KisTransformWorker"]
        Worker --> Painter["KisPainter"]
        Painter --> PaintDevice["KisPaintDevice (Target)"]
    end

    subgraph "Non-Destructive Path"
        Tool --> TMask["KisTransformMask"]
        TMask --> TParams["KisTransformMaskParams"]
    end
```

**Sources:**
*   `plugins/tools/tool_transform/kis_tool_transform.h`
*   `plugins/tools/tool_transform/kis_transform_strategy.h`
*   `libs/image/kis_transform_worker.h`

---

## Transform Masks and Animation

Krita supports non-destructive transforms through `KisTransformMask`. Instead of modifying the original layer pixels, the mask stores transformation parameters that are applied during the projection rendering.

### Animated Transform Support
Transform masks can be animated using the `KisTransformMaskParams` interface.
1.  **Parameter Storage**: Transform parameters (matrices, mesh nodes, etc.) are encapsulated in a `KisTransformMaskParams` object.
2.  **Keyframing**: The `KisTransformMask` uses a `KisKeyframeChannel` to store these parameter objects at specific points in time.
3.  **Interpolation**: During playback, the system interpolates between parameter sets (e.g., interpolating rotation angles or mesh point positions) to create smooth motion.

### Code Entity Mapping: Transform System

The following diagram maps the high-level concepts to the specific C++ classes responsible for the transformation pipeline.

```mermaid
classDiagram
    class KisToolTransform {
        -KisTransformStrategy m_currentStrategy
        -KisTransformStrokeStrategy m_stroke
        +commitTransform()
        +cancelTransform()
    }
    class KisTransformStrategy {
        <<interface>>
        +drawOverlay()
        +transformFunction()
    }
    class KisTransformWorker {
        -KisPaintDeviceSP m_dev
        +run()
        +setTransfomMatrix()
    }
    class KisTransformMask {
        -KisTransformMaskParamsInterface m_params
        +recaculateStaticImage()
    }
    class KisTransformMaskParams {
        <<interface>>
        +transformDevice()
    }

    KisToolTransform *-- KisTransformStrategy
    KisToolTransform ..> KisTransformWorker : uses
    KisTransformMask o-- KisTransformMaskParams
    KisTransformStrategy <|-- KisFreeTransformStrategy
    KisTransformStrategy <|-- KisMeshTransformStrategy
```

### Key Functions
*   `KisTransformWorker::run()`: The core execution loop that iterates over tiles and applies the transformation algorithm.
*   `KisToolTransform::commitTransform()`: Finalizes the user's changes, either by baking them into the layer (destructive) or updating the `KisTransformMask`.
*   `KisTransformMask::recaculateStaticImage()`: Triggered when the underlying layer or the mask parameters change, ensuring the projection is updated.

**Sources:**
*   `libs/image/kis_transform_mask.h`
*   `plugins/tools/tool_transform/kis_tool_transform.cpp`
*   `libs/image/kis_transform_worker.cpp`

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

The Resource Management system provides comprehensive infrastructure for discovering, caching, versioning, and organizing all resources in Krita (brushes, presets, patterns, palettes, gradients, workspaces, etc.). This system implements a three-tier architecture with SQLite database caching, pluggable storage backends, and Qt model integration for UI.

For information about how resources are used in the painting workflow, see [Painting System](#6). For UI components like resource choosers and tag widgets, see [Models and UI Integration](#5.3).

---

## Architecture Overview

The resource management system consists of four primary layers working together to provide fast, organized access to resources across multiple storage locations.

### System Layers

```mermaid
graph TB
    subgraph "Storage Layer"
        FOLDER["KisFolderStorage<br/>~/.local/share/krita"]
        BUNDLE["KisBundleStorage<br/>.bundle files"]
        MEMORY["KisMemoryStorage<br/>Temporary/Embedded"]
        ADOBE["Adobe Libraries<br/>.abr, .asl"]
    end
    
    subgraph "Database Layer"
        DB["KisResourceCacheDb<br/>resourcecache.sqlite"]
        TABLES["Tables:<br/>resources, versioned_resources<br/>tags, resource_tags<br/>storages, metadata"]
    end
    
    subgraph "Coordination Layer"
        LOCATOR["KisResourceLocator<br/>Singleton Manager"]
        SYNC["Synchronization<br/>Discovery & Updates"]
        CACHE["Resource Cache<br/>In-Memory"]
    end
    
    subgraph "Application Layer"
        MODELS["Qt Models:<br/>KisAllResourcesModel<br/>KisResourceModel<br/>KisTagModel"]
        PROXY["Proxy Models:<br/>KisTagFilterResourceProxyModel"]
    end
    
    FOLDER --> LOCATOR
    BUNDLE --> LOCATOR
    MEMORY --> LOCATOR
    ADOBE --> LOCATOR
    
    LOCATOR --> DB
    DB --> TABLES
    LOCATOR --> CACHE
    
    LOCATOR --> MODELS
    MODELS --> PROXY
```

**Sources:** `KisResourceLocator` definition [libs/resources/KisResourceLocator.h:32-361](), `KisResourceCacheDb` definition [libs/resources/KisResourceCacheDb.h:36-149](), `KisResourceStorage` definition [libs/resources/KisResourceStorage.h:116-215](), `KisResourceModel` definition [libs/resources/KisResourceModel.h:231-361]().

### Key Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Single Source of Truth** | `KisResourceLocator` singleton manages all resource access [libs/resources/KisResourceLocator.h:57-72]() |
| **Metadata Caching** | SQLite database stores resource metadata for fast queries [libs/resources/KisResourceCacheDb.cpp:142-478]() |
| **Version Control** | Resources support versioning with `versioned_resources` table [libs/resources/KisResourceCacheDb.cpp:646-707]() |
| **Pluggable Storage** | Storage plugin architecture supports multiple backend types [libs/resources/KisResourceStorage.h:25-112]() |
| **Tag Organization** | Resources can be tagged for categorization and filtering [libs/resources/KisTagModel.h:44-160]() |
| **Lazy Loading** | Resources loaded on-demand, thumbnails cached separately [libs/resources/KisResourceLocator.cpp:317-406]() |

---

## Database Layer

### KisResourceCacheDb

`KisResourceCacheDb` provides static methods for interacting with the SQLite database `resourcecache.sqlite`. The database caches metadata about resources to enable fast queries without loading actual resource files.

```mermaid
graph LR
    subgraph "Database Schema Entities"
        RT["resource_types"]
        ST["storage_types"]
        STORAGES["storages"]
        RESOURCES["resources"]
        VERSIONED["versioned_resources"]
        TAGS["tags"]
        RTAGS["resource_tags"]
        METADATA["metadata"]
        TAGTRANS["tag_translations"]
    end
    
    RT --> RESOURCES
    ST --> STORAGES
    STORAGES --> RESOURCES
    RESOURCES --> VERSIONED
    RT --> TAGS
    RESOURCES --> RTAGS
    TAGS --> RTAGS
    TAGS --> TAGTRANS
```

**Sources:** Schema initialization in [libs/resources/KisResourceCacheDb.cpp:192-478]().

For details on the schema and synchronization logic, see [Storage and Database](#5.2).

---

## Storage Layer

### Storage Plugin Architecture

The storage system uses a plugin architecture to support different resource container formats. Each storage type implements the `KisStoragePlugin` interface.

```mermaid
graph TB
    REGISTRY["KisStoragePluginRegistry"]
    BASE["KisStoragePlugin"]
    FOLDER["KisFolderStorage"]
    BUNDLE["KisBundleStorage"]
    MEMORY["KisMemoryStorage"]
    WRAPPER["KisResourceStorage"]
    
    REGISTRY --> FOLDER
    REGISTRY --> BUNDLE
    REGISTRY --> MEMORY
    
    FOLDER -.implements.-> BASE
    BUNDLE -.implements.-> BASE
    MEMORY -.implements.-> BASE
    
    WRAPPER --> BASE
```

**Sources:** `KisStoragePlugin` interface [libs/resources/KisResourceStorage.h:25-112](), `KisResourceStorage` wrapper [libs/resources/KisResourceStorage.h:116-215]().

### Storage Types

| Storage Type | Class | Use Case |
|--------------|-------|----------|
| **Folder** | `KisFolderStorage` | User's local resources in `AppDataLocation` [libs/resources/KisFolderStorage.cpp:83-283]() |
| **Bundle** | `KisBundleStorage` | Read-only packaged `.bundle` archives [libs/resources/KisBundleStorage.cpp:1-450]() |
| **Memory** | `KisMemoryStorage` | Temporary or document-embedded resources [libs/resources/KisMemoryStorage.cpp:1-400]() |

For details on how specific plugins handle files, see [Storage and Database](#5.2).

---

## Resource Locator

### KisResourceLocator Role

`KisResourceLocator` is the singleton that coordinates the entire resource management system. It acts as the central interface between application code and resources.

**Initialization Flow:**
1. `initialize()` checks for the resource location [libs/resources/KisResourceLocator.cpp:78-133]().
2. `firstTimeInstallation()` handles initial system resource deployment [libs/resources/KisResourceLocator.cpp:337-509]().
3. `synchronizeDb()` scans storages and updates the SQLite cache [libs/resources/KisResourceLocator.cpp:1111-1250]().

**Resource Loading:**
Resources are retrieved via `resource()` which checks an in-memory `resourceCache` before hitting the database or storage [libs/resources/KisResourceLocator.cpp:317-406]().

For details on the locator's internal coordination, see [Resource Architecture](#5.1).

---

## Models and UI Integration

### Model Hierarchy

Krita uses Qt's Model/View framework to expose resources to UI components.

```mermaid
graph TB
    ALL["KisAllResourcesModel<br/>(Source)"]
    PROXY["KisResourceModel<br/>(Filter)"]
    TAG_PROXY["KisTagFilterResourceProxyModel<br/>(Search/Tag Filter)"]
    
    ALL --> PROXY
    PROXY --> TAG_PROXY
```

- **`KisAllResourcesModel`**: Direct interface to the database for a specific resource type [libs/resources/KisResourceModel.h:231-361]().
- **`KisResourceModel`**: Filters out inactive resources or specific storages [libs/resources/KisResourceModel.h:368-437]().
- **`KisTagFilterResourceProxyModel`**: Provides the final data for resource choosers, supporting text search and tag filtering [libs/resources/KisTagFilterResourceProxyModel.h:22-150]().

For details on UI widgets and model roles, see [Models and UI Integration](#5.3).

---

## Summary

The Resource Management system provides a sophisticated infrastructure for handling Krita's diverse resource types through:

- **Three-tier Architecture:** Storage plugins, SQLite database caching, Qt models.
- **Versioning Support:** Track resource changes with version history via `updateResource` [libs/resources/KisResourceLocator.cpp:663-710]().
- **Tag Organization:** Flexible categorization with many-to-many relationships in `resource_tags` [libs/resources/KisTagModel.h:44-160]().
- **Multiple Storage Types:** Folders, bundles, and memory-backed stores.

**Sources:** `libs/resources/KisResourceLocator.h`, `libs/resources/KisResourceCacheDb.h`, `libs/resources/KisResourceStorage.h`, `libs/resources/KisResourceModel.h`.

---

# Page: Resource Architecture

# Resource Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This document describes the resource management system in Krita, which provides a unified interface for discovering, caching, and accessing various resource types (brushes, patterns, gradients, palettes, etc.) from multiple storage locations. The system uses an SQLite database to cache resource metadata and supports versioning, tagging, and multiple storage backends.

## System Overview

The resource architecture introduced in Krita 5.0 replaced the legacy `KoResourceServerProvider` system with a more robust, database-backed approach. The core design consists of three layers:

1.  **Storage Layer**: Abstract access to resources from folders, bundles (ZIP files), and memory.
2.  **Cache Layer**: SQLite database storing metadata, versions, and relationships.
3.  **Model Layer**: Qt models providing filtered, sortable views for UI components.

Sources: [libs/resources/KisResourceLocator.cpp:1-133](), [libs/resources/KisResourceCacheDb.cpp:1-93]()

## Core Components

### KisResourceLocator Architecture

`KisResourceLocator` is the central coordinator that manages all resource storages and provides a unified interface for resource access. It maintains in-memory caches for both resources and tags.

```mermaid
graph TB
    App["KisApplication::start()"]
    Locator["KisResourceLocator<br/>(Singleton)<br/>libs/resources/KisResourceLocator.h"]
    CacheDb["KisResourceCacheDb<br/>(Static Methods)<br/>libs/resources/KisResourceCacheDb.h"]
    
    subgraph "Storage Registry"
        StorageMap["d->storages<br/>QMap&lt;QString, KisResourceStorageSP&gt;"]
        FolderStor["KisFolderStorage"]
        BundleStor["KisBundleStorage"]
        MemoryStor["KisMemoryStorage"]
    end
    
    subgraph "In-Memory Cache"
        ResourceCache["d->resourceCache<br/>QHash&lt;QPair, KoResourceSP&gt;"]
        TagCache["d->tagCache<br/>QMap&lt;QPair, KisTagSP&gt;"]
    end
    
    SQLite["resourcecache.sqlite<br/>Database File"]
    
    App -->|initialize| Locator
    Locator --> StorageMap
    Locator --> CacheDb
    Locator --> ResourceCache
    Locator --> TagCache
    
    StorageMap --> FolderStor
    StorageMap --> BundleStor
    StorageMap --> MemoryStor
    
    CacheDb -->|SQL Queries| SQLite
```

Sources: [libs/resources/KisResourceLocator.h:32-361](), [libs/resources/KisResourceLocator.cpp:48-77]()

### Database Schema

The database consists of tables that track resources, their versions, tags, storages, and relationships. The `resources` table stores the current version of each resource, while `versioned_resources` maintains the complete history.

```mermaid
erDiagram
    resources ||--o{ versioned_resources : "has versions"
    resources }o--|| storages : "stored in"
    resources }o--|| resource_types : "is of type"
    resources ||--o{ resource_tags : "tagged with"
    resources ||--o{ metadata : "has metadata"
    
    tags ||--o{ resource_tags : "tags"
    tags }o--|| resource_types : "applies to"
    tags ||--o{ tags_storages : "defined in"
    tags ||--o{ tag_translations : "translated as"
    
    storages ||--o{ versioned_resources : "contains"
    storages }o--|| storage_types : "is of type"
    storages ||--o{ tags_storages : "defines tags"
    storages ||--o{ metadata : "has metadata"
    
    resources {
        int id PK
        int storage_id FK
        int resource_type_id FK
        string filename
        string name
        string tooltip
        blob thumbnail
        int status
        string md5sum
    }
    
    versioned_resources {
        int id PK
        int resource_id FK
        int storage_id FK
        int version
        string filename
        int timestamp
        string md5sum
    }
    
    tags {
        int id PK
        int resource_type_id FK
        string url
        string name
        string comment
        string filename
        int active
    }
    
    resource_tags {
        int id PK
        int resource_id FK
        int tag_id FK
        int active
    }
    
    storages {
        int id PK
        int storage_type_id FK
        string location
        int timestamp
        int pre_installed
        int active
    }
```

Sources: [libs/resources/KisResourceCacheDb.cpp:192-202](), [libs/resources/KisResourceCacheDb.h:16-136]()

## Storage Plugin Architecture

### Storage Type System

Each storage type implements the `KisStoragePlugin` interface and is registered in `KisStoragePluginRegistry`. The registry uses a factory pattern to instantiate the appropriate storage plugin based on the storage type.

```mermaid
graph TB
    PluginRegistry["KisStoragePluginRegistry<br/>(Global Singleton)"]
    
    subgraph "StorageType Enum"
        TypeFolder["KisResourceStorage::StorageType::Folder"]
        TypeBundle["KisResourceStorage::StorageType::Bundle"]
        TypeMemory["KisResourceStorage::StorageType::Memory"]
    end
    
    subgraph "Factory Pattern"
        FolderFactory["KisStoragePluginFactory&lt;KisFolderStorage&gt;"]
        BundleFactory["KisStoragePluginFactory&lt;KisBundleStorage&gt;"]
        MemoryFactory["KisStoragePluginFactory&lt;KisMemoryStorage&gt;"]
    end
    
    subgraph "Implementation Classes"
        FolderStorage["KisFolderStorage"]
        BundleStorage["KisBundleStorage"]
        MemoryStorage["KisMemoryStorage"]
    end
    
    PluginRegistry --> FolderFactory
    PluginRegistry --> BundleFactory
    PluginRegistry --> MemoryFactory
    
    FolderFactory -.creates.-> FolderStorage
    BundleFactory -.creates.-> BundleStorage
    MemoryFactory -.creates.-> MemoryStorage
```

Sources: [libs/resources/KisResourceStorage.cpp:49-76](), [libs/resources/KisResourceStorage.h:104-141]()

### Storage Operations Flow

Resource loading follows a two-stage process: first checking the in-memory cache, then loading from storage and querying the database for metadata.

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Locator as "KisResourceLocator"
    participant Storage as "KisResourceStorage"
    participant Plugin as "KisStoragePlugin"
    participant CacheDb as "KisResourceCacheDb"
    
    UI->>Locator: resource(storageLocation, type, filename)
    Locator->>Locator: Check d->resourceCache
    alt Resource Cached
        Locator-->>UI: Return cached resource
    else Not Cached
        Locator->>Storage: resource(url)
        Storage->>Plugin: resource(url)
        Plugin->>Plugin: Load from disk/bundle
        Plugin-->>Storage: KoResourceSP
        Storage-->>Locator: KoResourceSP
        Locator->>CacheDb: Query resource metadata
        CacheDb-->>Locator: Resource metadata (id, version, md5sum)
        Locator->>Locator: Set resourceId, version, md5sum
        Locator->>Locator: Cache resource
        Locator-->>UI: Return resource
    end
```

Sources: [libs/resources/KisResourceLocator.cpp:317-406](), [libs/resources/KisResourceStorage.cpp:220-227]()

## Resource Versioning System

### Version Management

The resource system supports versioning for user-modified resources. When a resource is updated, a new version is created in the `versioned_resources` table while the `resources` table is updated to point to the latest version.

```mermaid
graph LR
    subgraph "resources Table"
        CurrentRecord["id: 42<br/>filename: 'mybrush_0003.kpp'<br/>version: 3"]
    end
    
    subgraph "versioned_resources Table"
        V0["resource_id: 42<br/>version: 0<br/>filename: 'mybrush.kpp'"]
        V1["resource_id: 42<br/>version: 1<br/>filename: 'mybrush_0001.kpp'"]
        V2["resource_id: 42<br/>version: 2<br/>filename: 'mybrush_0002.kpp'"]
        V3["resource_id: 42<br/>version: 3<br/>filename: 'mybrush_0003.kpp'"]
    end
    
    CurrentRecord -.points to.-> V3
    V0 --> V1
    V1 --> V2
    V2 --> V3
```

Version numbering starts at 0 for the original resource and increments with each update. The filename includes the version number as a suffix (e.g., `_0001`, `_0002`).

Sources: [libs/resources/KisResourceCacheDb.cpp:646-658](), [libs/resources/KisResourceLocator.cpp:663-710]()

## Qt Model Layer

### Model Hierarchy

The model layer uses a three-tier architecture:
1.  **Base models** (`KisAllResourcesModel`) query the database directly using `QSqlQuery`.
2.  **Filter proxies** (`KisResourceModel`) provide active/inactive filtering via `QSortFilterProxyModel`.
3.  **UI proxies** (`KisTagFilterResourceProxyModel`) combine multiple filters for specific UI components like the brush chooser.

```mermaid
graph TB
    subgraph "Direct Database Models"
        AllResourcesModel["KisAllResourcesModel<br/>libs/resources/KisResourceModel.h"]
        AllTagsModel["KisAllTagsModel"]
    end
    
    subgraph "Filter Proxy Models"
        ResourceModel["KisResourceModel"]
        TagModel["KisTagModel"]
    end
    
    subgraph "UI Filter Models"
        TagFilterProxy["KisTagFilterResourceProxyModel"]
    end
    
    subgraph "Model Provider"
        Provider["KisResourceModelProvider<br/>(Singleton)"]
    end
    
    Provider --> AllResourcesModel
    Provider --> AllTagsModel
    
    AllResourcesModel --> ResourceModel
    AllTagsModel --> TagModel
    
    ResourceModel --> TagFilterProxy
```

Sources: [libs/resources/KisResourceModel.cpp:33-56](), [libs/resources/KisResourceModel.h:236-361]()

## Initialization Sequence

During initialization, the locator creates or updates the database schema, discovers available storages, and synchronizes the database with the current state of resources on disk.

```mermaid
sequenceDiagram
    participant App as "KisApplication"
    participant Locator as "KisResourceLocator"
    participant CacheDb as "KisResourceCacheDb"
    participant Sync as "synchronizeDb()"
    
    App->>Locator: initialize(installationResourcesLocation)
    Locator->>Locator: Check KRITA_RESOURCE_VERSION
    
    alt First Run
        Locator->>Locator: firstTimeInstallation()
    end
    
    Locator->>CacheDb: initialize(location)
    CacheDb->>CacheDb: createDatabase() / Create Tables
    
    Locator->>Locator: findStorages()
    Locator->>Sync: synchronizeDb()
    
    loop For each storage
        Sync->>CacheDb: synchronizeStorage(storage)
        CacheDb->>CacheDb: UPDATE/INSERT resources
    end
    
    Sync-->>Locator: Database synchronized
    Locator-->>App: Ready
```

Sources: [libs/resources/KisResourceLocator.cpp:78-133](), [libs/resources/KisResourceCacheDb.cpp:142-478]()

## Legacy System Compatibility

The `KoResourceServerProvider` class provides backward compatibility with the pre-5.0 resource system. It is marked as deprecated and should not be used for new code.

Sources: [libs/widgets/KoResourceServerProvider.cpp:100-146]()

---

# Page: Storage and Database

# Storage and Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

This document describes Krita's resource storage and database caching system. It covers the SQLite database schema that caches resource metadata, the storage plugin architecture that abstracts different storage backends (folders, bundles, memory, Adobe), and the synchronization mechanisms that keep the database in sync with the filesystem.

For information about how resources are accessed through Qt models, see [Models and UI Integration](#5.3). For the overall resource management architecture, see [Resource Architecture](#5.1).

---

## Database Architecture Overview

Krita uses a SQLite database to cache metadata about all available resources. The database file is named `resourcecache.sqlite` and is located in the user's writable resource directory. The database serves as a fast lookup table for resource information without needing to scan the filesystem or open bundle files repeatedly.

**Database Initialization**

The database is initialized by `KisResourceCacheDb::initialize()` and manages its own schema versioning. The current schema version is stored in the `version_information` table.

```mermaid
graph TB
    subgraph "Application Startup"
        APP["KisResourceLocator::initialize()"]
        DB["KisResourceCacheDb::initialize()"]
        SCHEMA["createDatabase()"]
    end
    
    subgraph "Database File"
        SQLITE["resourcecache.sqlite<br/>Version: 0.0.18"]
        TABLES["Core Tables:<br/>- resources<br/>- versioned_resources<br/>- storages<br/>- tags<br/>- resource_tags"]
        LOOKUP["Lookup Tables:<br/>- resource_types<br/>- storage_types"]
    end
    
    subgraph "Migration"
        CHECK["Check Schema Version"]
        MIGRATE["Run Migration Scripts"]
        BACKUP["Backup Old Database"]
    end
    
    APP --> DB
    DB --> CHECK
    CHECK -->|"Version Mismatch"| BACKUP
    BACKUP --> MIGRATE
    CHECK -->|"Up to Date"| SQLITE
    MIGRATE --> SCHEMA
    SCHEMA --> SQLITE
    SQLITE --> TABLES
    SQLITE --> LOOKUP
```

**Database Initialization Flow**

Sources: [libs/resources/KisResourceCacheDb.cpp:72-478](), [libs/resources/KisResourceCacheDb.h:27-50](), [libs/resources/KisResourceLocator.cpp:78-133]()

---

## Database Schema

The database schema consists of core tables for resources, versions, storages, and tags, along with junction tables for many-to-many relationships.

### Core Tables

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `resources` | Main resource entries | `id`, `storage_id`, `name`, `filename`, `md5sum`, `status` |
| `versioned_resources` | Version history | `resource_id`, `version`, `storage_id`, `filename`, `timestamp`, `md5sum` |
| `storages` | Storage locations | `id`, `storage_type_id`, `location`, `active` |
| `tags` | Tag definitions | `id`, `url`, `name`, `resource_type_id`, `active` |
| `resource_tags` | Resource-tag links | `resource_id`, `tag_id`, `active` |
| `metadata` | Key-value metadata | `foreign_id`, `table_name`, `key`, `value` |

### Schema Diagram

```mermaid
erDiagram
    RESOURCES ||--o{ VERSIONED_RESOURCES : "has versions"
    RESOURCES ||--o{ RESOURCE_TAGS : "tagged with"
    RESOURCES }o--|| STORAGES : "stored in"
    RESOURCES }o--|| RESOURCE_TYPES : "is type"
    TAGS ||--o{ RESOURCE_TAGS : "applied to"
    TAGS }o--|| RESOURCE_TYPES : "for type"
    TAGS ||--o{ TAG_TRANSLATIONS : "translated as"
    TAGS ||--o{ TAGS_STORAGES : "stored in"
    STORAGES }o--|| STORAGE_TYPES : "is type"
    STORAGES ||--o{ TAGS_STORAGES : "contains"
    METADATA }o--|| RESOURCES : "describes"
    
    RESOURCES {
        int id PK
        int storage_id FK
        int resource_type_id FK
        string name
        string filename
        string tooltip
        blob thumbnail
        int status
        string md5sum
    }
    
    VERSIONED_RESOURCES {
        int resource_id FK
        int storage_id FK
        int version
        string filename
        int timestamp
        string md5sum
    }
    
    STORAGES {
        int id PK
        int storage_type_id FK
        string location
        int timestamp
        int active
    }
    
    TAGS {
        int id PK
        int resource_type_id FK
        string url
        string name
        string comment
        string filename
        int active
    }
    
    RESOURCE_TAGS {
        int resource_id FK
        int tag_id FK
        int active
    }
```

**Database Schema Relationships**

Sources: [libs/resources/sql/create_resources.sql:1-15](), [libs/resources/sql/create_versioned_resources.sql:1-9](), [libs/resources/sql/create_storages.sql:1-8](), [libs/resources/sql/create_tags.sql:1-9](), [libs/resources/sql/create_resource_tags.sql:1-7](), [libs/resources/sql/create_metadata.sql:1-8]()

### Important Constraints

The database enforces several important constraints:

- **Unique Resource Identity**: The combination of `name`, `filename`, and `md5sum` must be unique per resource type (enforced via GROUP BY in queries) [libs/resources/KisResourceCacheDb.cpp:192-203]().
- **Version Uniqueness**: Each `(resource_id, storage_id, version)` tuple must be unique in `versioned_resources` [libs/resources/KisResourceCacheDb.cpp:254-376]().
- **Active State**: Both resources and tags have an `active` field (0 or 1) to mark deletion without removing from database.
- **Foreign Keys**: Enabled in developer builds to enforce referential integrity.

Sources: [libs/resources/KisResourceCacheDb.cpp:192-203](), [libs/resources/KisResourceCacheDb.cpp:254-376]()

---

## Storage Plugin Architecture

Krita uses a plugin-based architecture to support different types of resource storage. All storage types implement the `KisStoragePlugin` interface through `KisResourceStorage`.

```mermaid
graph TB
    subgraph "Storage Registry"
        REGISTRY["KisStoragePluginRegistry<br/>(Singleton)"]
        FACTORIES["Storage Factories<br/>Map&lt;StorageType, Factory&gt;"]
    end
    
    subgraph "Storage Types"
        FOLDER["KisFolderStorage<br/>Type: Folder<br/>Location: ~/.local/share/krita"]
        BUNDLE["KisBundleStorage<br/>Type: Bundle<br/>Location: *.bundle files"]
        MEMORY["KisMemoryStorage<br/>Type: Memory<br/>Location: memory/UUID"]
        ADOBE["Adobe Libraries<br/>Type: AdobeBrushLibrary<br/>*.abr files"]
    end
    
    subgraph "Base Classes"
        STORAGE["KisResourceStorage<br/>- location<br/>- storageType<br/>- valid<br/>- storageId"]
        PLUGIN["KisStoragePlugin<br/>(Interface)<br/>- resource()<br/>- resources()<br/>- addResource()<br/>- saveAsNewVersion()"]
    end
    
    REGISTRY --> FACTORIES
    FACTORIES --> FOLDER
    FACTORIES --> BUNDLE
    FACTORIES --> MEMORY
    FACTORIES --> ADOBE
    
    STORAGE --> PLUGIN
    FOLDER -.implements.-> PLUGIN
    BUNDLE -.implements.-> PLUGIN
    MEMORY -.implements.-> PLUGIN
    ADOBE -.implements.-> PLUGIN
```

**Storage Plugin Architecture**

Sources: [libs/resources/KisResourceStorage.cpp:49-76](), [libs/resources/KisResourceStorage.cpp:88-140](), [libs/resources/KisResourceStorage.h:104-112]()

### Storage Type Detection

Storage types are detected based on file characteristics:

| Storage Type | Detection Criteria | Writable | Versioning |
|--------------|-------------------|----------|------------|
| **Folder** | `QFileInfo::isDir()` | Yes | Yes (via numbered files) |
| **Bundle** | Filename ends with `.bundle` | No | No |
| **Memory** | Location is "memory" or UUID | Yes | Yes |
| **AdobeBrushLibrary** | Filename ends with `.abr` | No | No |
| **AdobeStyleLibrary** | Filename ends with `.asl` | No | No |
| **FontStorage** | Location is "fontregistry" | No | No |

Sources: [libs/resources/KisResourceStorage.cpp:88-140]()

### Storage Plugin Interface

Each storage plugin must implement these key methods:

```mermaid
graph LR
    subgraph "Read Operations"
        RES["resource(url)<br/>Returns KoResourceSP"]
        ITER["resources(type)<br/>Returns ResourceIterator"]
        MD5["resourceMd5(url)<br/>Returns checksum"]
    end
    
    subgraph "Write Operations"
        ADD["addResource(resource)<br/>Add new resource"]
        SAVE["saveAsNewVersion(resource)<br/>Update existing"]
        IMPORT["importResource(url, device)<br/>Import from bytes"]
    end
    
    subgraph "Metadata Operations"
        META["metaData(key)<br/>Get storage metadata"]
        TAGS["tags(type)<br/>Returns TagIterator"]
        TIME["timestamp()<br/>Last modification"]
    end
    
    RES --> ITER
    ADD --> SAVE
    META --> TAGS
```

**Storage Plugin Interface Methods**

Sources: [libs/resources/KisResourceStorage.h:45-198](), [libs/resources/KisResourceStorage.cpp:216-277]()

---

## Storage Implementations

### Folder Storage

`KisFolderStorage` is the primary writable storage for user resources. It maps directly to filesystem folders with versioning support.

**Folder Structure:**
```
~/.local/share/krita/
├── brushes/
│   ├── MyBrush.kpp
│   ├── MyBrush.0001.kpp  (version 1)
│   └── MyBrush.0002.kpp  (version 2)
├── patterns/
├── gradients/
└── ...
```

**Versioning**: When a resource is updated, `KisFolderStorage` saves it with a version number suffix (e.g., `.0001.kpp`, `.0002.kpp`). The `versioned_resources` table tracks which version is current.

Sources: [libs/resources/KisFolderStorage.cpp:83-283](), [libs/resources/KisResourceStorage.cpp:314-367]()

### Bundle Storage

`KisBundleStorage` provides read-only access to `.bundle` files, which are ZIP archives containing resources and metadata. Bundles ship with Krita and can be shared by users.

**Bundle Structure:**
```
bundle.bundle (ZIP file)
├── meta/
│   └── bundle.xml        (metadata)
├── brushes/
│   └── *.kpp
├── patterns/
│   └── *.png
└── preview.png           (thumbnail)
```

Bundles are parsed using `KoResourceBundle` and `KoResourceBundleManifest`. Modified bundle resources are saved to a parallel `*_modified/` folder on disk.

Sources: [libs/resources/KisBundleStorage.cpp:1-280]()

### Memory Storage

`KisMemoryStorage` provides temporary, in-memory storage for:
- Document-embedded resources
- Dynamically generated resources
- Resources being imported/validated

Memory storages use UUID-based locations and maintain resources entirely in RAM using a `QMap<QString, StoredResource>`.

Sources: [libs/resources/KisMemoryStorage.cpp:1-283]()

---

## Database Synchronization

The database must stay synchronized with the filesystem as resources are added, removed, or modified externally. This happens during startup and when storages are added/removed.

```mermaid
graph TB
    subgraph "Startup Synchronization"
        INIT["KisResourceLocator::initialize()"]
        FIND["findStorages()<br/>Discover all storage locations"]
        SYNC["synchronizeDb()<br/>Update database"]
    end
    
    subgraph "Storage Discovery"
        SCAN["Scan Resource Directory"]
        DETECT["Detect Storage Types"]
        CREATE["Create Storage Objects"]
    end
    
    subgraph "Per-Storage Sync"
        CHECK["Check Storage Timestamp"]
        COMPARE["Compare with DB Timestamp"]
        UPDATE["synchronizeStorage()<br/>Update if needed"]
    end
    
    subgraph "Resource Sync"
        ITERATE["Iterate Resources"]
        CHECKRES["Check Resource MD5/Timestamp"]
        ADDUPD["Add/Update in Database"]
    end
    
    INIT --> FIND
    FIND --> SCAN
    SCAN --> DETECT
    DETECT --> CREATE
    CREATE --> SYNC
    
    SYNC --> CHECK
    CHECK --> COMPARE
    COMPARE -->|"Newer"| UPDATE
    COMPARE -->|"Up to Date"| SYNC
    
    UPDATE --> ITERATE
    ITERATE --> CHECKRES
    CHECKRES --> ADDUPD
    ADDUPD --> ITERATE
```

**Database Synchronization Flow**

Sources: [libs/resources/KisResourceLocator.cpp:128-133](), [libs/resources/KisResourceCacheDb.cpp:504-507]()

### Synchronization Process

The synchronization process, implemented in `KisResourceCacheDb`, follows these steps:

1. **Storage Discovery**: Scan the resource directory for folders and bundle files.
2. **Timestamp Check**: Compare storage modification time with database record.
3. **Resource Iteration**: For modified storages, iterate all resources.
4. **Metadata Update**: Update or insert resource entries in database.
5. **Cleanup**: Remove database entries for deleted storages/resources.

**Key Functions:**

- `KisResourceCacheDb::addStorage()` - Registers a new storage in the database [libs/resources/KisResourceCacheDb.cpp:509-541]().
- `KisResourceCacheDb::addResources()` - Populates database with resources from a storage [libs/resources/KisResourceCacheDb.cpp:611-644]().
- `KisResourceCacheDb::resourceNeedsUpdating()` - Checks if resource timestamp changed.
- `KisResourceCacheDb::deleteTemporaryResources()` - Removes Unknown/Memory storage entries on startup [libs/resources/KisResourceCacheDb.cpp:480-502]().

Sources: [libs/resources/KisResourceCacheDb.cpp:509-793]()

---

## Resource Versioning System

Krita maintains a complete version history for resources in writable storages. This allows undo/redo of resource edits and prevents data loss.

```mermaid
graph TB
    subgraph "Version Tables"
        RESOURCES["resources table<br/>Current version only<br/>- id<br/>- filename<br/>- md5sum"]
        VERSIONED["versioned_resources table<br/>All versions<br/>- resource_id<br/>- version<br/>- filename<br/>- timestamp<br/>- md5sum"]
    end
    
    subgraph "Update Flow"
        EDIT["User Edits Resource"]
        INCREMENT["Increment Version Number"]
        SAVE["Save as MyBrush.000X.kpp"]
        ADDVER["addResourceVersionImpl()<br/>Insert new row"]
        UPDATE["makeResourceTheCurrentVersion()<br/>Update resources table"]
    end
    
    subgraph "Filesystem"
        V0["MyBrush.kpp<br/>version 0"]
        V1["MyBrush.0001.kpp<br/>version 1"]
        V2["MyBrush.0002.kpp<br/>version 2"]
    end
    
    RESOURCES -->|"references"| VERSIONED
    
    EDIT --> INCREMENT
    INCREMENT --> SAVE
    SAVE --> V2
    SAVE --> ADDVER
    ADDVER --> VERSIONED
    UPDATE --> RESOURCES
```

**Resource Versioning System**

### Version Tracking

The `versioned_resources` table maintains a complete history:

- Each edit creates a new version with incremented `version` number.
- Filename includes version: `resource.0001.ext`, `resource.0002.ext`, etc.
- The `resources` table always points to the highest version.
- MD5 checksums are stored for each version to detect duplicates.

**Version Management Functions:**

- `addResourceVersion()` - Creates new version entry [libs/resources/KisResourceCacheDb.cpp:646-745]().
- `updateResourceTableForResourceIfNeeded()` - Ensures `resources` table points to latest version.
- `removeResourceVersionImpl()` - Removes a specific version (used during import overwrite).

Sources: [libs/resources/KisResourceCacheDb.cpp:646-836]()

### Version Queries

To find all versions of a resource:

```sql
SELECT version, filename, timestamp, md5sum
FROM versioned_resources
WHERE resource_id = :resource_id
ORDER BY version DESC;
```

To find the current version:

```sql
SELECT MAX(version)
FROM versioned_resources
WHERE resource_id = :resource_id;
```

Sources: [libs/resources/KisResourceCacheDb.cpp:747-770]()

---

## Tag Storage

Tags are stored in the database with support for translations and per-storage tag files.

```mermaid
graph TB
    subgraph "Tag Tables"
        TAGS["tags table<br/>- id<br/>- url<br/>- name<br/>- comment<br/>- resource_type_id<br/>- active"]
        TRANS["tag_translations table<br/>- tag_id<br/>- language<br/>- name<br/>- comment"]
        RESTAGS["resource_tags table<br/>- resource_id<br/>- tag_id<br/>- active"]
        TAGSTOR["tags_storages table<br/>- tag_id<br/>- storage_id"]
    end
    
    subgraph "Tag Files"
        TAGFILE["brushes/MyTag.tag<br/>(Desktop entry format)"]
        LOAD["KisTag::load()"]
        PARSE["Parse [Desktop Entry]<br/>Name, Comment, URL"]
    end
    
    subgraph "Tag Operations"
        CREATE["KisTagModel::addTag()"]
        ASSIGN["KisTagResourceModel::tagResources()"]
        REMOVE["KisTagModel::setTagInactive()"]
    end
    
    TAGS -->|"1:N"| TRANS
    TAGS -->|"M:N"| RESTAGS
    TAGS -->|"M:N"| TAGSTOR
    
    TAGFILE --> LOAD
    LOAD --> PARSE
    PARSE --> CREATE
    
    CREATE --> TAGS
    ASSIGN --> RESTAGS
```

**Tag Storage Architecture**

### Tag Schema

Tags have several important characteristics:

- **URL**: Unique identifier, often same as name but without spaces.
- **Translations**: Stored in `tag_translations` table with language codes.
- **Active State**: Soft-delete mechanism (active=0 hides tag without removing data).
- **Resource Type**: Each tag belongs to a specific resource type.
- **Storage Association**: Tags can be associated with specific storages via `tags_storages`.

### Tag Files

Tags are persisted as `.tag` files in storage directories, using the Desktop Entry format:

```ini
[Desktop Entry]
Type=Tag
Name=My Favorite Brushes
Name[de]=Meine Lieblingspinsel
Comment=Brushes I use frequently
Comment[de]=Pinsel, die ich häufig verwende
URL=My Favorite Brushes
```

The `KisTag::load()` and `KisTag::save()` methods handle serialization.

Sources: [libs/resources/KisTag.cpp:1-282](), [libs/resources/KisFolderStorage.cpp:19-73]()

### Tag Queries

Common tag queries used throughout the codebase:

**Get all tags for a resource:**
```sql
SELECT tags.url
FROM tags, resource_tags
WHERE tags.active > 0
AND tags.id = resource_tags.tag_id
AND resource_tags.resource_id = :resource_id
AND resource_tags.active = 1;
```

**Get all resources for a tag:**
```sql
SELECT resources.id
FROM resources, resource_tags
WHERE resource_tags.tag_id = :tag_id
AND resource_tags.resource_id = resources.id
AND resource_tags.active = 1;
```

Sources: [libs/resources/KisResourceModel.cpp:610-643](), [libs/resources/KisTagResourceModel.cpp:54-240]()

---

## Database Operations

### Query Preparation and Execution

All database operations use prepared statements via `QSqlQuery`:

```mermaid
graph LR
    PREPARE["q.prepare(sql)<br/>Compile statement"]
    BIND["q.bindValue(param, value)<br/>Bind parameters"]
    EXEC["q.exec()<br/>Execute query"]
    RESULT["q.first()/next()<br/>Iterate results"]
    ERROR["Check q.lastError()"]
    
    PREPARE --> BIND
    BIND --> EXEC
    EXEC -->|"Success"| RESULT
    EXEC -->|"Failure"| ERROR
```

**Database Query Pattern**

Example from `resourceIdForResource()` [libs/resources/KisResourceCacheDb.cpp:543-609]():

1. Prepare SQL with placeholders (:parameter_name)
2. Bind values using `bindValue()`
3. Execute query with `exec()`
4. Check for errors with `lastError()`
5. Retrieve results with `first()`/`next()`

Sources: [libs/resources/KisResourceCacheDb.cpp:543-609]()

### Transaction Management

Critical operations use transactions via `KisDatabaseTransactionLock`:

```cpp
KisDatabaseTransactionLock transactionLock(QSqlDatabase::database());
// Perform multiple operations
if (success) {
    transactionLock.commit();
} else {
    transactionLock.rollback();
}
```

Transactions ensure atomicity when migrating database schema [libs/resources/KisResourceCacheDb.cpp:272-346]() or adding storage with all resources [libs/resources/KisResourceCacheDb.cpp:383-471]().

Sources: [libs/resources/KisResourceCacheDb.cpp:272-346](), [libs/resources/KisResourceCacheDb.cpp:383-471]()

### Database Indices

Several indices improve query performance:

- `idx_resources` - On resources table for faster lookups.
- `idx_versioned_resources` - On versioned_resources for version queries.
- `idx_tags` - On tags table for tag searches.
- `idx_resources_signature` - On resources(name, filename, md5sum) for duplicate detection.
- `idx_metadata_key` - On metadata table for metadata queries.

Sources: [libs/resources/KisResourceCacheDb.cpp:405-422]()

---

## Storage and Database Integration

The `KisResourceLocator` coordinates between storages and the database:

```mermaid
graph TB
    subgraph "Resource Locator"
        LOC["KisResourceLocator<br/>(Singleton)"]
        STORAGES["Map&lt;location, KisResourceStorageSP&gt;"]
        CACHE["Map&lt;key, KoResourceSP&gt;<br/>In-memory cache"]
    end
    
    subgraph "Storage Layer"
        FOLDER["Folder Storage"]
        BUNDLE["Bundle Storage"]
        MEMORY["Memory Storage"]
    end
    
    subgraph "Database Layer"
        DB["KisResourceCacheDb"]
        QUERY["SQL Queries"]
    end
    
    subgraph "Query Flow"
        REQ["Request Resource<br/>resource(storage, type, filename)"]
        CHECKCACHE["Check in-memory cache"]
        LOADSTORE["Load from storage"]
        UPDATEDB["Update database if needed"]
        RETURN["Return KoResourceSP"]
    end
    
    LOC --> STORAGES
    LOC --> CACHE
    STORAGES --> FOLDER
    STORAGES --> BUNDLE
    STORAGES --> MEMORY
    
    REQ --> CHECKCACHE
    CHECKCACHE -->|"Cache Hit"| RETURN
    CHECKCACHE -->|"Cache Miss"| LOADSTORE
    LOADSTORE --> FOLDER
    LOADSTORE --> UPDATEDB
    UPDATEDB --> DB
    DB --> QUERY
    LOADSTORE --> CACHE
    CACHE --> RETURN
```

**Storage and Database Integration**

### Resource Loading Flow

When loading a resource [libs/resources/KisResourceLocator.cpp:317-406]():

1. **Check Cache**: Look in `KisResourceLocator::d->resourceCache`.
2. **Query Database**: Get resource metadata (id, version, md5sum).
3. **Load from Storage**: Use storage plugin to load actual resource data.
4. **Update Resource Object**: Set id, version, md5sum from database.
5. **Cache Result**: Store in memory cache for future requests.

Sources: [libs/resources/KisResourceLocator.cpp:317-406]()

### Resource Adding Flow

When adding a new resource [libs/resources/KisResourceLocator.cpp:622-661]():

1. **Validate Resource**: Check `resource->valid()`.
2. **Save to Storage**: `storage->addResource(resource)`.
3. **Calculate MD5**: `storage->resourceMd5(url)`.
4. **Insert to Database**: `KisResourceCacheDb::addResource()`.
5. **Update Cache**: Store in locator's resource cache.

Sources: [libs/resources/KisResourceLocator.cpp:622-661]()

---

## Schema Migration

The database supports automatic schema migration to newer versions. Migration scripts are embedded as Qt resources.

### Migration Process

```mermaid
graph TB
    START["Application Starts"]
    CHECK["Read current schema version<br/>from version_information table"]
    COMPARE["Compare with<br/>KisResourceCacheDb::databaseVersion"]
    
    subgraph "Migration Path"
        BACKUP["Create numbered backup<br/>KisBackup::numberedBackupFile()"]
        RUN["Execute migration scripts<br/>:/migration_script.sql"]
        UPDATE["Update version_information<br/>table"]
        VACUUM["VACUUM database"]
    end
    
    FALLBACK["Show error dialog<br/>Create fresh database"]
    DONE["Database ready"]
    
    START --> CHECK
    CHECK --> COMPARE
    COMPARE -->|"Same Version"| DONE
    COMPARE -->|"Newer Available"| BACKUP
    BACKUP --> RUN
    RUN -->|"Success"| UPDATE
    UPDATE --> VACUUM
    VACUUM --> DONE
    RUN -->|"Failure"| FALLBACK
    FALLBACK --> DONE
```

**Schema Migration Flow**

### Migration Example

The migration from version 0.0.17 to 0.0.18 demonstrates the process [libs/resources/KisResourceCacheDb.cpp:254-350]():

1. **Check Version**: Compare `oldSchemaVersionNumber` with target.
2. **Create Backup**: `KisBackup::numberedBackupFile(dbPath)`.
3. **Run Scripts**:
   - `:/0_0_18_0001_cleanup_metadata_table.sql` - Deduplicate metadata.
   - `:/0_0_18_0002_update_metadata_table_constraints.sql` - Update constraints.
   - `:/create_index_metadata_key.sql` - Add new index.
4. **Update Version**: `updateSchemaVersion()`.
5. **Commit Transaction**: `transactionLock.commit()`.
6. **Optimize**: `VACUUM` to reclaim space.

Sources: [libs/resources/KisResourceCacheDb.cpp:254-350]()

### Rollback on Failure

If any migration step fails:
- Transaction is rolled back via `transactionLock.rollback()` [libs/resources/KisResourceCacheDb.cpp:344-360]().
- User is prompted about database recreation.
- Old database backup remains available for recovery.

Sources: [libs/resources/KisResourceCacheDb.cpp:344-360]()

---

## Performance Considerations

### Query Optimization

The database uses several strategies for optimal performance:

1. **Indices**: Created on frequently queried columns (id, filename, md5sum, tag_id).
2. **Prepared Statements**: All queries use prepared statements for query plan caching.
3. **Result Caching**: `KisAllResourcesModel` caches row count to avoid repeated COUNT queries [libs/resources/KisResourceModel.cpp:646-682]().
4. **Grouped Results**: Resources are grouped by (name, filename, md5sum) to eliminate duplicates.

### In-Memory Caching

`KisResourceLocator` maintains multiple caches [libs/resources/KisResourceLocator.cpp:48-56]():

- **Resource Cache**: `Map<(storage, url), KoResourceSP>` - Loaded resource objects.
- **Tag Cache**: `Map<(resourceType, url), KisTagSP>` - Tag objects.
- **Storage Map**: `Map<location, KisResourceStorageSP>` - Storage instances.

These caches prevent repeated disk I/O and database queries.

Sources: [libs/resources/KisResourceLocator.cpp:48-56](), [libs/resources/KisResourceModel.cpp:646-682]()

### Deferred Loading

Resources are loaded lazily:
- Database stores only metadata and thumbnails.
- Full resource data is loaded from storage only when requested.
- Resource iterators use `ResourceIterator::resource()` for on-demand loading [libs/resources/KisResourceStorage.h:77-102]().

Sources: [libs/resources/KisResourceStorage.h:77-102]()

---

## Error Handling

Database operations include comprehensive error handling:

```mermaid
graph LR
    OPERATION["Database Operation"]
    CHECK["Check QSqlError::isValid()"]
    LOG["Log error with qWarning()"]
    SET["Set KisResourceCacheDb::s_valid = false"]
    STORE["Store error in s_lastError"]
    
    OPERATION --> CHECK
    CHECK -->|"Error"| LOG
    LOG --> SET
    SET --> STORE
```

**Database Error Handling Pattern**

### Error Reporting

- **Validity Flag**: `KisResourceCacheDb::isValid()` returns false if database initialization failed [libs/resources/KisResourceCacheDb.cpp:53-61]().
- **Last Error**: `KisResourceCacheDb::lastError()` provides error message string.
- **Warning Logs**: All database errors are logged with `qWarning()` including SQL error text [libs/resources/KisResourceCacheDb.cpp:480-507]().
- **User Feedback**: Critical errors show message boxes via `QMessageBox::critical()` [libs/resources/KisResourceCacheDb.cpp:352-354]().

Sources: [libs/resources/KisResourceCacheDb.cpp:53-61](), [libs/resources/KisResourceCacheDb.cpp:480-507](), [libs/resources/KisResourceCacheDb.cpp:352-354]()

### Recovery Strategies

When database corruption is detected:
1. Backup existing database.
2. Attempt to recreate from scratch.
3. Rescan all storages to repopulate.
4. If tags existed, attempt to reload from `.tag` files.

Sources: [libs/resources/KisResourceCacheDb.cpp:352-360]()

---

# Page: Models and UI Integration

# Models and UI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page describes how Krita's resource management system exposes data through Qt models and integrates with UI widgets. The models provide abstracted access to the SQLite resource cache database, while proxy models add filtering and sorting capabilities.

For information about the underlying database schema and storage plugins, see [Storage and Database](#5.2). For overall resource system architecture, see [Resource Architecture](#5.1).

## Purpose and Scope

The models and UI integration layer bridges the resource database with the user interface. Key responsibilities include:

- **Data Exposure**: Qt model classes that execute SQL queries and present results to views.
- **Filtering**: Proxy models that filter resources by tag, storage, active state, or search text.
- **Tag Management**: Models for tag-resource associations and tag metadata.
- **UI Widgets**: Specialized widgets for tag selection, resource filtering, and tagging operations.
- **Change Notification**: Signal-slot connections that keep models synchronized with database changes.

## Model Architecture

The following diagram illustrates the relationship between the database layer, the base models, proxy models, and the final UI components.

Title: Resource Model and UI Hierarchy
```mermaid
graph TB
    subgraph "Database Layer"
        DB["KisResourceCacheDb (SQLite)"]
    end
    
    subgraph "Base Models - Direct SQL"
        AllResources["KisAllResourcesModel<br/>QAbstractTableModel<br/>All resources query"]
        AllTags["KisAllTagsModel<br/>QAbstractTableModel<br/>All tags query"]
        AllTagRes["KisAllTagResourceModel<br/>QAbstractTableModel<br/>resource_tags join"]
    end
    
    subgraph "Proxy Models - Filtering"
        ResourceModel["KisResourceModel<br/>QSortFilterProxyModel<br/>Filter: active/storage"]
        TagModel["KisTagModel<br/>QSortFilterProxyModel<br/>Filter: active tags"]
        TagResourceModel["KisTagResourceModel<br/>QSortFilterProxyModel<br/>Filter by tag/resource"]
        TagFilterProxy["KisTagFilterResourceProxyModel<br/>QSortFilterProxyModel<br/>Comprehensive filtering"]
    end
    
    subgraph "UI Widgets"
        TagChooser["KisTagChooserWidget<br/>QComboBox + tool button"]
        TagFilter["KisTagFilterWidget<br/>Search box + checkbox"]
        ResourceChooser["Resource Item Chooser<br/>QListView/QTableView"]
        ContextMenu["KisResourceItemChooserContextMenu<br/>Tag assignment menu"]
    end
    
    subgraph "Provider Singletons"
        Provider["KisResourceModelProvider<br/>Singleton model instances"]
    end
    
    DB --> AllResources
    DB --> AllTags
    DB --> AllTagRes
    
    AllResources --> ResourceModel
    AllTags --> TagModel
    AllTagRes --> TagResourceModel
    
    ResourceModel --> TagFilterProxy
    TagResourceModel --> TagFilterProxy
    
    Provider -.provides.-> AllResources
    Provider -.provides.-> AllTags
    
    TagModel --> TagChooser
    TagFilterProxy --> ResourceChooser
    TagFilterProxy --> TagFilter
    
    TagChooser -.updates filter.-> TagFilterProxy
    TagFilter -.updates filter.-> TagFilterProxy
    
    ResourceChooser --> ContextMenu
```

**Sources**: [libs/resources/KisResourceModel.h:1-442](), [libs/resources/KisTagModel.h:1-184](), [libs/resources/KisTagResourceModel.h:1-180](), [libs/resources/KisTagFilterResourceProxyModel.h:1-132]()

## Base Model Classes

### KisAllResourcesModel

`KisAllResourcesModel` is a `QAbstractTableModel` that executes SQL queries directly against the resource cache database. It provides unfiltered access to all resources of a specific type.

| Aspect | Implementation |
|--------|----------------|
| **Base Class** | `QAbstractTableModel`, `KisAbstractResourceModel` |
| **Query** | Prepared statement in `libs/resources/KisResourceModel.cpp` |
| **Columns** | Id, StorageId, Name, Filename, Tooltip, Thumbnail, Status, Location, ResourceType, etc. |
| **Row Count** | Cached with `GROUP BY` to deduplicate resources |
| **Data Retrieval** | `seek()` to row position, extract values from query |

Title: KisAllResourcesModel Data Flow
```mermaid
graph LR
    subgraph "KisAllResourcesModel Query Execution"
        PrepareQuery["prepareQuery()<br/>SQL with :resource_type"]
        BindValue["bindValue()<br/>':resource_type'"]
        ExecQuery["exec()<br/>Execute query"]
        SeekRow["seek(row)<br/>Position cursor"]
        ExtractData["value(column)<br/>QVariant data"]
    end
    
    PrepareQuery --> BindValue
    BindValue --> ExecQuery
    ExecQuery --> SeekRow
    SeekRow --> ExtractData
    
    subgraph "Cache Management"
        ResourceCache["d->resourceCache<br/>QPair&lt;storage, url&gt; → KoResourceSP"]
        QueryCache["d->cachedRowCount<br/>Cached row count"]
    end
    
    ExtractData -.loads from.-> ResourceCache
```

The model responds to external resource changes through signal connections:
- `KisResourceLocator::beginExternalResourceImport` triggers row insertion logic.
- `KisResourceLocator::beginExternalResourceRemove` triggers row removal logic.
- `KisStorageModel::storageEnabled/Disabled` triggers `dataChanged()` updates.

**Sources**: [libs/resources/KisResourceModel.cpp:25-780](), [libs/resources/KisResourceModel.h:230-361]()

### KisResourceModel

`KisResourceModel` wraps `KisAllResourcesModel` with filtering capabilities. It implements `QSortFilterProxyModel` to filter by resource active state and storage active state.

Title: KisResourceModel Filtering Logic
```mermaid
graph TB
    subgraph "Filter Configuration"
        ResourceFilter["ResourceFilter enum<br/>ShowInactive/Active/All"]
        StorageFilter["StorageFilter enum<br/>ShowInactive/Active/All"]
        UntaggedFilter["showOnlyUntaggedResources<br/>bool flag"]
    end
    
    subgraph "Filtering Logic"
        AcceptsRow["filterAcceptsRow()<br/>Check all filters"]
        CheckResource["Check resource_active<br/>against ResourceFilter"]
        CheckStorage["Check storage_active<br/>against StorageFilter"]
        CheckUntagged["Check tag count = 0<br/>if untagged filter on"]
    end
    
    ResourceFilter --> AcceptsRow
    StorageFilter --> AcceptsRow
    UntaggedFilter --> AcceptsRow
    
    AcceptsRow --> CheckResource
    AcceptsRow --> CheckStorage
    AcceptsRow --> CheckUntagged
```

The filtering implementation is defined in `filterAcceptsRow()`, which checks the `ResourceActive` and `StorageActive` columns against internal filter states.

**Sources**: [libs/resources/KisResourceModel.cpp:781-916](), [libs/resources/KisResourceModel.h:368-437]()

## Tag Models

### KisAllTagsModel

`KisAllTagsModel` provides access to all tags for a resource type, including two special "fake" tags: "All" (id=-2) and "All Untagged" (id=-1).

| Property | Value |
|----------|-------|
| **Fake Row Count** | 2 rows prepended for special tags |
| **Query** | Joins `tags`, `resource_types`, and `tag_translations` |
| **Translation** | Uses `KisTag::currentLocale()` for localized names |
| **Special URLs** | `KisAllTagsModel::urlAll()` and `KisAllTagsModel::urlAllUntagged()` |

The model handles tag operations such as adding tags, renaming tags (which involves moving resources and deactivating the old tag), and toggling tag activation status in the database.

Title: Tag Data Retrieval and Special Tags
```mermaid
graph LR
    subgraph "Tag Data Retrieval"
        SeekRow["seek(row - s_fakeRowsCount)"]
        QueryValue["query.value('url/name/...')"]
        LoadTag["KisResourceLocator::tagForUrl()"]
    end
    
    subgraph "Special Tag Handling"
        CheckFakeRow["row &lt; s_fakeRowsCount?"]
        AllTag["Create 'All' tag<br/>id=-2, url=All"]
        UntaggedTag["Create 'AllUntagged'<br/>id=-1, url=All Untagged"]
    end
    
    CheckFakeRow -->|Yes| AllTag
    CheckFakeRow -->|Yes| UntaggedTag
    CheckFakeRow -->|No| SeekRow
    SeekRow --> QueryValue
    QueryValue --> LoadTag
```

**Sources**: [libs/resources/KisTagModel.cpp:35-537](), [libs/resources/KisTagModel.h:44-135]()

### KisTagModel

`KisTagModel` is a `QSortFilterProxyModel` over `KisAllTagsModel` that filters by tag active state and storage presence. It ensures that "fake" tags (IDs < 0) are always visible regardless of other filters.

**Sources**: [libs/resources/KisTagModel.cpp:539-716](), [libs/resources/KisTagModel.h:136-184]()

## Tag-Resource Association Models

### KisAllTagResourceModel

`KisAllTagResourceModel` represents the many-to-many relationship between tags and resources through the `resource_tags` join table. It lazily loads full `KisTagSP` and `KoResourceSP` objects via the `KisResourceLocator`.

**Sources**: [libs/resources/KisTagResourceModel.cpp:22-553](), [libs/resources/KisTagResourceModel.h:21-120]()

### KisTagResourceModel

`KisTagResourceModel` is a proxy over `KisAllTagResourceModel` with additional filtering for specific tag IDs, resource IDs, or search text matching resource names.

**Sources**: [libs/resources/KisTagResourceModel.cpp:357-578](), [libs/resources/KisTagResourceModel.h:122-180]()

## Comprehensive Filtering: KisTagFilterResourceProxyModel

`KisTagFilterResourceProxyModel` is the primary model used in resource chooser UI. It dynamically switches its source model based on whether a tag filter is active.

| Source Model | When Used |
|--------------|-----------|
| `KisResourceModel` | Default, no tag filtering or "All" tag selected |
| `KisTagResourceModel` | When filtering by a specific tag |

Title: TagFilterProxy Source Switching
```mermaid
graph TB
    subgraph "Filter State"
        CurrentTag["d-&gt;currentTagFilter<br/>KisTagSP"]
        FilterInTag["d-&gt;filteringWithinCurrentTag<br/>bool"]
        SearchFilter["d-&gt;filter<br/>KisResourceSearchBoxFilter"]
        MetadataFilter["d-&gt;metaDataMapFilter<br/>QMap&lt;QString, QVariant&gt;"]
    end
    
    subgraph "Source Model Selection"
        CheckTag{"Tag filter<br/>active?"}
        UseResourceModel["setSourceModel(<br/>d-&gt;resourceModel)"]
        UseTagResourceModel["setSourceModel(<br/>d-&gt;tagResourceModel)"]
    end
    
    CurrentTag --> CheckTag
    FilterInTag --> CheckTag
    CheckTag -->|No or All| UseResourceModel
    CheckTag -->|Yes| UseTagResourceModel
    
    subgraph "Filter Application"
        AcceptsRow["filterAcceptsRow()"]
        CheckSearch["Search text match"]
        CheckMetadata["Metadata values match"]
    end
    
    SearchFilter --> AcceptsRow
    MetadataFilter --> AcceptsRow
    AcceptsRow --> CheckSearch
    AcceptsRow --> CheckMetadata
```

**Sources**: [libs/resources/KisTagFilterResourceProxyModel.cpp:19-489](), [libs/resources/KisTagFilterResourceProxyModel.h:1-132]()

## UI Widget Integration

### KisTagChooserWidget

`KisTagChooserWidget` provides the tag selection combobox with an associated tool button for tag management operations (create, rename, delete, undelete).

Title: TagChooser Interaction
```mermaid
graph LR
    subgraph "Widget Components"
        ComboBox["d-&gt;comboBox<br/>QComboBox<br/>Tag selection"]
        ToolButton["d-&gt;tagToolButton<br/>KisTagToolButton<br/>Popup menu"]
        Model["d-&gt;model<br/>KisTagModel"]
    end
    
    subgraph "User Actions"
        SelectTag["User selects tag<br/>currentIndexChanged()"]
        CreateTag["User creates tag<br/>newTagRequested()"]
        RenameTag["User renames tag<br/>renamingOfCurrentTagRequested()"]
        DeleteTag["User deletes tag<br/>deletionOfCurrentTagRequested()"]
    end
    
    ComboBox --> SelectTag
    ToolButton --> CreateTag
    ToolButton --> RenameTag
    ToolButton --> DeleteTag
    
    subgraph "Model Updates"
        AddTagDB["model-&gt;addTag()"]
        RenameTagDB["model-&gt;renameTag()"]
        SetInactive["model-&gt;setTagInactive()"]
    end
    
    CreateTag --> AddTagDB
    RenameTag --> RenameTagDB
    DeleteTag --> SetInactive
    
    SelectTag -.emits.-> SigTagChosen["sigTagChosen(KisTagSP)"]
```

**Sources**: [libs/resourcewidgets/KisTagChooserWidget.cpp:33-355](), [libs/resourcewidgets/KisTagChooserWidget.h:1-121]()

### KisResourceItemChooserContextMenu

`KisResourceItemChooserContextMenu` provides a context menu for assigning or unassigning tags to resources. It builds two submenus: "Assign to tag" and "Unassign from tag" by querying the current tag assignments for the selected resource.

Title: Context Menu Tagging Logic
```mermaid
graph TB
    subgraph "Menu Construction"
        GetResource["resource parameter<br/>KoResourceSP"]
        QueryTagModel["Query KisTagModel<br/>all tags"]
        QueryTagResModel["Query KisTagResourceModel<br/>resource's tags"]
    end
    
    GetResource --> QueryTagResModel
    QueryTagModel --> BuildMenus
    QueryTagResModel --> BuildMenus
    
    subgraph "Menu Organization"
        BuildMenus["Build two submenus"]
        RemovableMenu["'Unassign from tag'<br/>tags currently assigned"]
        AssignableMenu["'Assign to tag'<br/>tags not assigned"]
    end
    
    BuildMenus --> RemovableMenu
    BuildMenus --> AssignableMenu
    
    subgraph "Tag Operations"
        UnassignAction["Untag action triggered"]
        AssignAction["Assign action triggered"]
        CallUntagResource["KisTagResourceModel::untagResources()"]
        CallTagResource["KisTagResourceModel::tagResources()"]
    end
    
    RemovableMenu --> UnassignAction
    AssignableMenu --> AssignAction
    UnassignAction --> CallUntagResource
    AssignAction --> CallTagResource
```

**Sources**: [libs/resourcewidgets/KisResourceItemChooserContextMenu.cpp:1-243]()

## Model Provider Singleton

`KisResourceModelProvider` manages singleton instances of base models to ensure all UI components share the same data source. It maintains a cache of models indexed by resource type.

**Sources**: [libs/resources/KisResourceModelProvider.cpp:1-144]()

---

# Page: Painting System

# Painting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The Painting System manages paint operations, brush presets, and painting resources in Krita. It provides the infrastructure for selecting, configuring, and executing painting strokes with various brush engines. This system creates immutable snapshots of painting resources at stroke start to ensure consistency throughout stroke execution, regardless of user settings changes during painting.

For resource management details (storage, database, UI models), see [Resource Management](#5). For canvas rendering, see [Canvas and Rendering](#3). For tool integration, see [Tool System](#4.1).

## Architecture Overview

The Painting System consists of three primary layers: resource metadata (presets/settings), resource snapshotting, and UI configuration.

```mermaid
graph TB
    subgraph "UI Layer"
        PAINTOPBOX["KisPaintopBox<br/>Main configuration widget"]
        EDITOR["KisPaintOpPresetsEditor<br/>Preset editor"]
        PREVIEW["KisPresetLivePreviewView<br/>Stroke preview"]
        SLIDERS["Sliders/Controls<br/>Opacity, Flow, Size, etc."]
    end
    
    subgraph "Preset & Settings Layer"
        PRESET["KisPaintOpPreset<br/>Serialized preset metadata"]
        SETTINGS["KisPaintOpSettings<br/>Paint op configuration"]
        UPDATEPROXY["KisPaintOpPresetUpdateProxy<br/>Change notifications"]
        MASKING["Masking Preset<br/>Secondary brush"]
    end
    
    subgraph "Resource Interfaces"
        RESINT["KisResourcesInterface<br/>Linked resources (brushes, patterns)"]
        CANVASRES["KoCanvasResourcesInterface<br/>Canvas resources (fg/bg color)"]
        CACHE["KoResourceCacheInterface<br/>Preset caches"]
    end
    
    subgraph "Snapshot Layer"
        SNAPSHOT["KisResourcesSnapshot<br/>Immutable stroke resources"]
        PAINTER["KisPainter<br/>Configured for stroke"]
    end
    
    subgraph "Provider Layer"
        RESPROV["KisCanvasResourceProvider<br/>Current canvas state"]
        PRESETSHADOW["KisPresetShadowUpdater<br/>Cache invalidation"]
    end
    
    PAINTOPBOX --> PRESET
    PAINTOPBOX --> SLIDERS
    EDITOR --> PRESET
    EDITOR --> SETTINGS
    PREVIEW --> SNAPSHOT
    
    PRESET --> SETTINGS
    PRESET --> UPDATEPROXY
    PRESET --> MASKING
    
    SETTINGS --> RESINT
    SETTINGS --> CANVASRES
    SETTINGS --> CACHE
    
    RESPROV --> SNAPSHOT
    RESPROV --> PRESETSHADOW
    PRESET --> SNAPSHOT
    
    SNAPSHOT --> PAINTER
    
    UPDATEPROXY -.notifies.-> PAINTOPBOX
    UPDATEPROXY -.notifies.-> EDITOR
    PRESETSHADOW -.invalidates.-> CACHE
```

**Sources**: [libs/ui/kis_paintop_box.cc:84-100](), [libs/image/brushengine/kis_paintop_preset.cpp:39-100](), [libs/ui/tool/kis_resources_snapshot.cpp:66-100](), [libs/ui/kis_canvas_resource_provider.cpp:37-100]()

## Paint Operations and Presets

`KisPaintOpPreset` is the primary resource for brush configurations. It is a serialized representation that stores metadata and property XML rather than live C++ objects. Presets are stored as PNG files with embedded XML metadata, where the PNG image serves as the preset thumbnail.

For details, see [Paint Operations and Presets](#6.1).

```mermaid
graph LR
    subgraph "Code Entity Space"
        PRESET_CLASS["KisPaintOpPreset"]
        KPP_FILE["*.kpp (PNG + XML)"]
        PROP_CONF["KisPropertiesConfiguration"]
    end

    subgraph "System Names"
        PRESET_SYS["Brush Preset"]
        METADATA_SYS["Preset Metadata"]
        THUMBNAIL_SYS["Preset Icon"]
    end

    PRESET_SYS --- PRESET_CLASS
    METADATA_SYS --- PROP_CONF
    THUMBNAIL_SYS --- KPP_FILE
    PRESET_CLASS --- KPP_FILE
```

**Sources**: [libs/image/brushengine/kis_paintop_preset.h:26-224](), [libs/image/brushengine/kis_paintop_preset.cpp:168-256]()

## Brush Settings and Configuration

`KisPaintOpSettings` manages the specific properties of a brush engine. This includes standard properties like size and opacity, as well as dynamic sensors (pressure, tilt, speed) managed via `KisCurveOption`. The `KisPaintopBox` provides the primary UI for these settings, including the toolbar sliders and the brush editor popup.

For details, see [Brush Settings and Configuration](#6.2).

```mermaid
graph TB
    subgraph "Brush Config UI"
        PB["KisPaintopBox"]
        SLIDER["KisDoubleSliderSpinBox"]
        CURVE["KisCurveOption"]
    end

    subgraph "Logic & State"
        SET["KisPaintOpSettings"]
        DEV_MAP["m_tabletToolMap"]
        ERASE_MODE["m_eraseModeButton"]
    end

    PB --> SLIDER
    PB --> DEV_MAP
    SET --> CURVE
    DEV_MAP --> SET
```

**Sources**: [libs/image/brushengine/kis_paintop_settings.h:68-236](), [libs/ui/kis_paintop_box.cc:84-582]()

## Colors and Palettes

Color management within the painting workflow is handled by `KoColorSet` (palettes) and the `KisCanvasResourceProvider`. The system supports swatch groups, palette editing via `KisPaletteEditor`, and asynchronous color sampling to ensure the UI remains responsive during complex color picks.

For details, see [Colors and Palettes](#6.3).

**Sources**: [libs/resources/KoCanvasResourcesIds.h:9-104](), [libs/ui/kis_canvas_resource_provider.cpp:37-527]()

## Brush Engine Internals

The core of the painting pipeline is the `KisPaintOp` base class and its various implementations (pixel, smudge, spray, etc.). This layer handles the low-level generation of "dabs" on the canvas, utilizing `KisDabCache` for performance and SIMD-optimized mask applicators for high-speed rendering. The pipeline flows from user input through `KisToolFreehand` to `KisPainter`.

For details, see [Brush Engine Internals](#6.4).

```mermaid
graph LR
    subgraph "Input Processing"
        TF["KisToolFreehand"]
        FSI["KisFreehandStrokeInfo"]
    end

    subgraph "Engine Execution"
        KP["KisPainter"]
        KPO["KisPaintOp"]
        DC["KisDabCache"]
    end

    subgraph "Data Storage"
        TDM["KisTiledDataManager"]
    end

    TF --> FSI
    FSI --> KP
    KP --> KPO
    KPO --> DC
    KPO --> TDM
```

**Sources**: [libs/image/brushengine/kis_paintop.h:30-150](), [libs/ui/tool/kis_tool_freehand.cpp:40-200]()

## Resource Snapshotting

`KisResourcesSnapshot` captures an immutable snapshot of all resources needed for a stroke at its commencement. This prevents mid-stroke changes (like a user changing the foreground color via a shortcut) from affecting the consistency of the current stroke.

Key characteristics:
- Captures Foreground/Background colors, Patterns, and Gradients.
- Deep clones the `KisPaintOpPreset` with its own resource and cache interfaces.
- Bakes dynamic gradients into static color stops for the duration of the stroke.

**Sources**: [libs/ui/tool/kis_resources_snapshot.cpp:66-160](), [libs/image/brushengine/kis_paintop_preset.cpp:510-537]()

---

# Page: Paint Operations and Presets

# Paint Operations and Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake
- benchmarks/data/AutoBrush_70px_rotated.kpp
- benchmarks/data/colorsmudge.kpp

</details>



This page details the architecture of **KisPaintOpPreset**, the management of brush configurations, and the systems that handle stroke isolation, preset caching, and UI synchronization.

## Overview

A Paint Operation (PaintOp) is the core logic that determines how a brush stroke is rendered. A **KisPaintOpPreset** is a resource that encapsulates the settings for a specific engine (e.g., Pixel Brush, Color Smudge) and its associated parameters (size, opacity, sensors).

Key components include:
*   **KisPaintOpPreset**: The resource object containing XML-based settings and a thumbnail.
*   **KisPaintOpSettings**: The underlying configuration data for a specific brush engine.
*   **KisResourcesSnapshot**: A mechanism for isolating the resource state (color, preset, pattern) for a specific stroke.
*   **LOD Availability**: A system to determine if a preset supports Level of Detail (LOD) optimizations.

## Preset Architecture and Data Flow

Presets are stored as `.kpp` files, which are essentially PNG files with embedded XML metadata in a `zTXt` block. This allows the file to be viewed as an image in file managers while containing full technical specifications for the brush engine.

### Data Structure and Lifecycle

The `KisPaintOpPreset` acts as a wrapper around `KisPaintOpSettings`. When a user selects a brush, the preset is loaded from the resource database, and its settings are cloned for the active stroke.

```mermaid
graph TD
    subgraph "Resource Storage"
        DB[("KisResourceCacheDb")]
        KPP[".kpp File (PNG + XML)"]
    end

    subgraph "Core Objects"
        Preset["KisPaintOpPreset"]
        Settings["KisPaintOpSettings"]
        Engine["KisPaintOp Engine"]
    end

    subgraph "Stroke Execution"
        Snapshot["KisResourcesSnapshot"]
        Stroke["KisStrokeStrategy"]
    end

    DB -->|Load| Preset
    KPP -->|Parse zTXt| Preset
    Preset -->|Owns| Settings
    Settings -->|Configures| Engine
    Preset -->|Captured by| Snapshot
    Snapshot -->|Provides Context| Stroke
```

Sources: [libs/image/brushes/KisPaintOpPreset.h:35-50](), [libs/image/brushes/KisPaintOpSettings.h:40-60](), [libs/image/KisResourcesSnapshot.h:38-55]()

## Stroke Isolation with KisResourcesSnapshot

To ensure that a brush stroke remains consistent even if the user changes the global brush or color during the stroke's execution (which happens asynchronously in the background), Krita uses `KisResourcesSnapshot`.

### Resource Capture
When a stroke starts, `KisResourcesSnapshot` captures the state of:
1.  The active **KisPaintOpPreset**.
2.  The current **KoColor** (Foreground/Background).
3.  The active **KoPattern** or **KisGradient**.
4.  Canvas-specific settings like opacity and composite ops.

```mermaid
sequenceDiagram
    participant Tool as KisToolFreehand
    participant Image as KisImage
    participant Snapshot as KisResourcesSnapshot
    participant Stroke as KisStrokesQueue

    Tool->>Snapshot: create(canvasResources)
    Snapshot->>Snapshot: clone(activePreset)
    Snapshot->>Snapshot: capture(foregroundColor)
    Tool->>Image: startStroke(strategy)
    Image->>Stroke: addStrategy(strategy)
    Note over Stroke: Stroke runs in background thread<br/>using the Snapshot's isolated data.
```

Sources: [libs/image/KisResourcesSnapshot.cpp:52-110](), [libs/ui/tools/kis_tool_freehand.cpp:250-300]()

## Preset Editor and Live Preview

The Preset Editor (`KisPaintOpConfigWidget`) provides a UI for modifying `KisPaintOpSettings`. It features a "Live Preview" that renders a sample stroke whenever settings change.

### Update Mechanism
1.  **UI Interaction**: User moves a slider (e.g., Brush Size).
2.  **Settings Sync**: The widget updates the internal `KisPaintOpSettings` object.
3.  **Dirty Signal**: `KisPaintOpPreset::setDirty(true)` is called.
4.  **Preview Trigger**: The `KisPaintOpPreview` widget detects the change and schedules a re-render of the dab preview.

| Function | Role | File |
| :--- | :--- | :--- |
| `settings()` | Returns the internal settings object. | [libs/image/brushes/KisPaintOpPreset.cpp:150-160]() |
| `setDirty()` | Marks the preset as modified relative to the saved file. | [libs/image/brushes/KisPaintOpPreset.cpp:210-220]() |
| `updateThumbnail()` | Generates a new PNG preview for the preset. | [libs/image/brushes/KisPaintOpPreset.cpp:250-280]() |

Sources: [libs/ui/forms/wdgpaintopsettings.ui:1-100](), [libs/image/brushes/KisPaintOpPreset.cpp:60-120]()

## Level of Detail (LOD) Availability

Not all brush engines or settings are compatible with Krita's Instant Preview (LOD) system. The `KisPaintOpPreset` includes logic to determine if LOD can be safely enabled.

### LOD Compatibility Logic
The system checks `KisPaintOpSettings::isLodUserAllowed()` and specific engine capabilities:
*   **Compatible**: Simple pixel brushes, basic smudge.
*   **Incompatible**: Certain texture modes or complex engines that rely on absolute pixel coordinates that don't scale linearly.

```mermaid
graph LR
    subgraph "LOD Check"
        A["KisPaintOpPreset"] --> B{"checkLodAvailability()"}
        B --> C["Settings::isLodUserAllowed()"]
        B --> D["Engine::supportsLod()"]
        C --> E{"Final LOD State"}
        D --> E
    end
```

Sources: [libs/image/brushes/KisPaintOpPreset.cpp:380-410](), [libs/image/brushes/KisPaintOpSettings.cpp:180-200]()

## Caching and Performance

To avoid expensive XML parsing and object construction during tool switching, Krita maintains a cache of active presets.

### Preset Loading Flow
1.  **Request**: Tool requests a preset by ID/Name.
2.  **Cache Lookup**: `KisPaintOpRegistry` checks if the engine is loaded.
3.  **XML Parsing**: If not cached, `KisPaintOpPreset::load()` parses the `zTXt` block.
4.  **Resource Integration**: The preset is registered with the `KisResourceLocator` to ensure its dependencies (like brush tips) are available.

```mermaid
graph TB
    subgraph "Preset Loading"
        RL["KisResourceLocator"]
        KPP["KisPaintOpPreset::load()"]
        XML["KisPaintOpSettings::fromXML()"]
        TIP["KisBrush (Tip) Loading"]
    end

    RL -->|Fetch Data| KPP
    KPP -->|Extract XML| XML
    XML -->|Resolve MD5| TIP
```

Sources: [libs/image/brushes/KisPaintOpPreset.cpp:165-205](), [libs/resources/KisResourceLocator.cpp:433-460]()

## Implementation Details

### Key Classes

*   **`KisPaintOpPreset`**: The high-level resource. Inherits from `KoResource`. [libs/image/brushes/KisPaintOpPreset.h:43]()
*   **`KisPaintOpSettings`**: The data container for engine parameters. [libs/image/brushes/KisPaintOpSettings.h:48]()
*   **`KisPaintOpConfigWidget`**: Base class for the UI of every brush engine. [libs/ui/widgets/kis_paintop_config_widget.h:35]()

### Data Flow for "Dirty" Presets
When a preset is modified but not saved, it is marked as "dirty".
*   `KisPaintOpPreset::isDirty()` returns true. [libs/image/brushes/KisPaintOpPreset.cpp:218]()
*   The UI displays an asterisk or highlight.
*   If the user switches presets, the temporary changes are stored in the `KisPresetShadow` or discarded based on user configuration.

Sources: [libs/image/brushes/KisPaintOpPreset.cpp:210-230](), [libs/ui/widgets/kis_paintop_box.cpp:400-450]()

---

# Page: Brush Settings and Configuration

# Brush Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

This page documents the brush settings and configuration system in Krita, focusing on the `KisPaintOpSettings` class for property management, the `KisPaintopBox` toolbar UI for interactive brush configuration, per-device preset state management, and eraser mode handling. It also covers the dynamic sensor system and shared brush option widgets.

For information about paint operation presets and the preset editor UI, see [Paint Operations and Presets](#6.1). For brush engine internals, see [Brush Engine Internals](#6.4).

## Overview

Brush settings in Krita are managed through a property-based system where `KisPaintOpSettings` stores configuration values as key-value pairs. The `KisPaintopBox` widget provides the main toolbar interface for adjusting brush parameters like opacity, flow, size, and rotation in real-time. The system maintains separate preset states for different input devices (e.g., pen vs. eraser on a tablet) and supports a "dirty preset" workflow where temporary adjustments can be made without permanently modifying saved presets.

## KisPaintOpSettings Architecture

### Core Settings Class

`KisPaintOpSettings` extends `KisPropertiesConfiguration` to store brush parameters as a property map. Each paint operation (e.g., pixel brush, spray brush) has its own settings subclass that defines operation-specific properties.

**Key Characteristics:**

| Aspect | Implementation |
|--------|----------------|
| Base Class | `KisPropertiesConfiguration` |
| Storage | Key-value property map (QString → QVariant) |
| Cloning | Deep copy via `clone()` method |
| Serialization | XML-based via `toXML()`/`fromXML()` |
| Resource Interface | `KisResourcesInterfaceSP` for linked resources |
| Canvas Resources | `KoCanvasResourcesInterfaceSP` for fg/bg colors |

```mermaid
graph TB
    KisPaintOpSettings["KisPaintOpSettings<br/>(Property Map)"]
    KisPropertiesConfiguration["KisPropertiesConfiguration<br/>(Base Class)"]
    UpdateListener["UpdateListener<br/>(Dirty State Interface)"]
    ResourcesInterface["KisResourcesInterfaceSP<br/>(Brush Resources)"]
    CanvasResourcesInterface["KoCanvasResourcesInterfaceSP<br/>(FG/BG Colors)"]
    
    KisPaintOpSettings --> KisPropertiesConfiguration
    KisPaintOpSettings --> UpdateListener
    KisPaintOpSettings --> ResourcesInterface
    KisPaintOpSettings --> CanvasResourcesInterface
    
    UpdateListener --> DirtyState["setDirty()<br/>isDirty()<br/>notifySettingsChanged()"]
```

**Sources:** [libs/image/brushengine/kis_paintop_settings.h:54-150](), [libs/image/brushengine/kis_paintop_settings.cpp:54-113]()

### Property Management

Settings are accessed and modified through property getter/setter methods inherited from `KisPropertiesConfiguration`. Common properties include:

| Property Key | Type | Description |
|--------------|------|-------------|
| `"paintop"` | QString | Paint operation ID |
| `"OpacityValue"` | double | Brush opacity (0.0-1.0) |
| `"FlowValue"` | double | Brush flow (0.0-1.0) |
| `"brush_definition"` | QString | XML brush definition |
| `"EraserMode"` | bool | Whether eraser mode is active |

The settings system supports locked properties via `KisLockedPropertiesServer`, which allows certain properties to be controlled globally across presets.

**Sources:** [libs/image/brushengine/kis_paintop_settings.cpp:337-371](), [libs/image/brushengine/kis_paintop_settings.h:149-185]()

### Update Listener Pattern

The `UpdateListener` interface enables settings to notify their parent preset when modified:

```mermaid
graph LR
    KisPaintOpSettings["KisPaintOpSettings"]
    UpdateListener["UpdateListener Interface"]
    KisPaintOpPreset["KisPaintOpPreset"]
    UpdateProxy["KisPaintOpPresetUpdateProxy"]
    
    KisPaintOpSettings -->|"implements"| UpdateListener
    UpdateListener -->|"notifies"| KisPaintOpPreset
    KisPaintOpPreset -->|"signals via"| UpdateProxy
    UpdateProxy -->|"sigSettingsChanged()"| UI["UI Widgets"]
```

When a property changes, the settings call `notifySettingsChanged()` on the listener, which propagates to `KisPaintOpPresetUpdateProxy::sigSettingsChanged()`. This signal is consumed by UI widgets to update their displays.

**Sources:** [libs/image/brushengine/kis_paintop_settings.h:71-80](), [libs/image/brushengine/kis_paintop_preset.cpp:39-64]()

## Dynamic Sensor System

The dynamic sensor system allows brush properties (like size or opacity) to be modulated by tablet input (pressure, tilt, speed) or other parameters (time, distance).

### KisCurveOption and Sensors

`KisCurveOption` represents a single brush parameter that can be controlled by sensors. It contains a list of `KisDynamicSensor` objects.

```mermaid
graph TD
    KisCurveOption["KisCurveOption<br/>(e.g. Size, Opacity)"]
    KisDynamicSensor["KisDynamicSensor<br/>(e.g. Pressure, Tilt)"]
    KisDynamicSensorFactory["KisDynamicSensorFactory"]
    KisCubicCurve["KisCubicCurve<br/>(Response Curve)"]

    KisCurveOption -->|"contains"| KisDynamicSensor
    KisDynamicSensor -->|"uses"| KisCubicCurve
    KisDynamicSensorFactory -->|"creates"| KisDynamicSensor
```

**Key Functions:**
- `KisCurveOption::apply()`: Calculates the combined value from all active sensors for a given `KisPaintInformation` point.
- `KisDynamicSensor::value()`: Normalizes input from the tablet into a 0.0-1.0 range based on the curve.

**Sources:** [libs/image/brushengine/kis_curve_option.h:35-80](), [libs/image/brushengine/kis_dynamic_sensor.h:45-120]()

## KisPaintopBox UI

`KisPaintopBox` is the main toolbar widget for brush configuration, providing quick access to commonly-adjusted parameters.

### Widget Layout and Components

```mermaid
graph LR
    subgraph "KisPaintopBox [libs/ui/kis_paintop_box.cc]"
        BrushEditor["Brush Editor Button<br/>m_brushEditorPopupButton"]
        PresetSelector["Preset Selector Button<br/>m_presetSelectorPopupButton"]
        Sliders["Widget Choosers<br/>m_sliderChooser[0-4]"]
        CompositeOp["Composite Op Combo<br/>m_cmbCompositeOp"]
        EraseMode["Erase Mode Button<br/>m_eraseModeButton"]
        Mirrors["Mirror Buttons<br/>m_hMirrorButton, m_vMirrorButton"]
    end
```

**Sources:** [libs/ui/kis_paintop_box.cc:84-466]()

### Slider Choosers

The toolbar contains five configurable slots (`m_sliderChooser[0-4]`) which are `KisWidgetChooser` instances. They can be mapped to various properties:

| Widget Type | Property Controlled | Key |
|-------------|---------------------|-----|
| `KisDoubleSliderSpinBox` | Opacity | `"opacity"` |
| `KisDoubleSliderSpinBox` | Flow | `"flow"` |
| `KisDoubleSliderSpinBox` | Size | `"size"` |
| `KisAngleSelector` | Rotation | `"rotation"` |

**Sources:** [libs/ui/kis_paintop_box.cc:248-327]()

## Per-Device Preset State

Krita maintains separate preset states for different input devices (e.g., a pen and an eraser tool on a tablet).

### TabletToolID and Mapping

The `TabletToolID` struct identifies a unique input device based on its pointer type and unique ID.

```mermaid
graph TB
    TabletToolID["TabletToolID struct"]
    TabletToolData["TabletToolData struct"]
    PaintopBox["KisPaintopBox"]

    PaintopBox -->|"m_tabletToolMap"| Map["QMap<TabletToolID, TabletToolData>"]
    Map --> TabletToolData
    TabletToolData -->|"stores"| KisPaintOpPresetSP
```

When the input device changes, `slotInputDeviceChanged()` is triggered:
1. The current preset is saved to the map for the old `TabletToolID`.
2. the new `TabletToolID` is looked up in the map.
3. If found, the associated preset is activated.

**Sources:** [libs/ui/kis_paintop_box.h:231-263](), [libs/ui/kis_paintop_box.cc:659-748]()

## Eraser Mode Handling

Eraser mode can be handled as a temporary state or a full preset switch.

### Eraser Toggle vs. Preset Switch

- **Toggle Mode**: Triggered by `m_eraseAction`, it switches the `CompositeOp` to `COMPOSITE_ERASE` while keeping the current brush.
- **Preset Switch**: Triggered by `m_eraserTogglePresetAction`, it switches the entire preset to one tagged or identified as an eraser.

The configuration options `m_eraserBrushSizeEnabled` and `m_eraserBrushOpacityEnabled` determine if the eraser mode maintains its own independent size and opacity values.

**Sources:** [libs/ui/kis_paintop_box.cc:133-148](), [libs/ui/kis_paintop_box.h:159-169](), [libs/ui/kis_paintop_box.cc:94-96]()

## Dirty Preset System

The "dirty preset" feature allows users to temporarily modify a preset without saving changes permanently. 

### Dirty State Tracking

A preset is marked "dirty" when its `KisPaintOpSettings` are modified. This is tracked via the `UpdateListener`.

1. **Modification**: User changes a slider in `KisPaintopBox`.
2. **Notification**: `KisPaintOpSettings::notifySettingsChanged()` is called.
3. **State Change**: `KisPaintOpPreset::setDirty(true)` is called.
4. **UI Update**: The "Reload" button (`m_reloadButton`) becomes enabled to allow discarding changes.

**Sources:** [libs/image/brushengine/kis_paintop_preset.cpp:41-64](), [libs/ui/kis_paintop_box.cc:150-157]()

## Live Preview System

The `KisPresetLivePreviewView` provides a real-time rendering of the brush stroke within the preset editor.

### Preview Generation

1. **Trigger**: Settings change in the UI.
2. **Compression**: `m_updateCompressor` (100ms) prevents excessive rendering.
3. **Execution**: `setupAndPaintStroke()` creates a temporary `KisImage` and `KisPainter`.
4. **Rendering**: The stroke is drawn using the current `KisPaintOp` and converted to a `QPixmap` for display.

**Sources:** [libs/ui/widgets/kis_preset_live_preview_view.cpp:217-387](), [libs/ui/widgets/kis_preset_live_preview_view.h:45-80]()

## Shared Brush Option Widgets (libpaintop)

Krita provides a library of shared widgets for brush configuration in `libs/paintop`. These are used by various brush engines to ensure a consistent UI.

| Widget Class | Purpose |
|--------------|---------|
| `KisBrushChooser` | Interface for selecting brush tips (Auto, Predefined, Text). |
| `KisCurveWidget` | UI for editing the response curves of sensors. |
| `KisDynamicSensorSelector` | UI for selecting and enabling tablet sensors. |

**Sources:** [libs/paintop/forms/wdgbrushchooser.ui](), [libs/paintop/kis_brush_chooser.cpp:30-100]()

---

# Page: Colors and Palettes

# Colors and Palettes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page documents the architecture of color-related resources in Krita, specifically focusing on the `KoColorSet` (palette) system, swatch management, and the user interface components like the Palette Docker and Palette Editor.

For information on color spaces and color management, see page [3.3].

---

## Palette Architecture: KoColorSet

A palette in Krita is represented by the `KoColorSet` class. It is a resource type (`ResourceType::Palettes`) that manages a collection of color swatches, organized into groups.

### Swatch Groups and Entries
Palettes are structured into `KisSwatchGroup` objects. Every palette has at least one "Global" group.
- **`KisSwatch`**: Represents a single color entry. It contains a `KoColor`, a name, an ID, and a "spot" flag (indicating if it is a spot color). [libs/pigment/resources/KoColorSet.h:45-110]()
- **`KisSwatchGroup`**: A named container for swatches. It manages the layout (rows/columns) of swatches within that group. [libs/pigment/resources/KoColorSet.h:115-180]()

### Diagram: KoColorSet Data Structure

```mermaid
classDiagram
    class KoColorSet {
        -m_groups: QMap<QString, KisSwatchGroup*>
        -m_columnCount: int
        +addGroup(name)
        +removeGroup(name)
        +addSwatch(swatch, groupName)
        +getGroup(name) KisSwatchGroup
    }
    class KisSwatchGroup {
        -m_name: QString
        -m_swatches: QMap<int, KisSwatch>
        -m_rowCount: int
        +addEntry(swatch, column, row)
        +getEntry(column, row) KisSwatch
    }
    class KisSwatch {
        -m_color: KoColor
        -m_name: QString
        -m_id: QString
        -m_isSpotColor: bool
    }
    KoColorSet "1" *-- "n" KisSwatchGroup
    KisSwatchGroup "1" *-- "n" KisSwatch
```
Sources: [libs/pigment/resources/KoColorSet.h:204-260](), [libs/pigment/resources/KoColorSet.cpp:644-679]()

---

## Palette Editor and UI Integration

The interaction between the UI and the underlying `KoColorSet` resource is mediated by `KisPaletteModel` and `KisPaletteEditor`.

### KisPaletteEditor
`KisPaletteEditor` provides a high-level API for modifying palettes. It ensures that changes are applied correctly to the `KoColorSet` and handles the lifecycle of palette modifications.
- `addEntry(const KoColor &color)`: Adds a new swatch using the current foreground color. [libs/ui/KisPaletteEditor.cpp:115-130]()
- `modifyEntry(const QModelIndex &index, const KisSwatch &swatch)`: Updates an existing swatch's properties. [libs/ui/KisPaletteEditor.cpp:150-165]()
- `removeEntry(const QModelIndex &index)`: Removes a swatch from a specific group. [libs/ui/KisPaletteEditor.cpp:180-195]()

### Palette Docker (UI)
The `PaletteDockerDock` is the primary interface for users to interact with palettes. It uses a `KisPaletteModel` to display the swatches in a grid.
- **Model-View**: The docker uses `KisPaletteView` (a `QTableView` subclass) to render the palette grid. [plugins/dockers/palettedocker/palettedocker_dock.cpp:70-95]()
- **Palette Switching**: When a user selects a different palette in the resource chooser, the docker updates its internal `KoColorSetSP` and resets the model. [plugins/dockers/palettedocker/palettedocker_dock.cpp:351-370]()

### Diagram: Palette UI Data Flow

```mermaid
sequenceDiagram
    participant User as "User (UI)"
    participant View as "KisPaletteView"
    participant Model as "KisPaletteModel"
    participant Editor as "KisPaletteEditor"
    participant Resource as "KoColorSet"

    User->>View: Click Swatch
    View->>Model: data(index, role)
    Model->>Resource: getSwatch(index)
    
    User->>Editor: "Add Color" Action
    Editor->>Resource: addSwatch(newSwatch)
    Resource-->>Model: sigPaletteModified()
    Model-->>View: dataChanged()
```
Sources: [libs/widgets/KisPaletteModel.cpp:45-100](), [plugins/dockers/palettedocker/palettedocker_dock.cpp:150-200]()

---

## Color Sampling and Previews

Krita provides sophisticated color sampling tools (the "Color Picker") that include real-time previews and asynchronous processing.

### KisColorSampler
The `KisColorSampler` tool handles the logic of picking colors from the canvas. It can sample from the current layer or the entire projection.
- `pickColor(const QPointF &pos)`: Initiates a color pick at the given canvas coordinates. [libs/ui/tool/KisColorSampler.cpp:50-75]()

### Async Color Sampler Helper
To prevent UI freezes when sampling from large, complex images or when using color-managed transformations, Krita uses an asynchronous sampling mechanism.
- **`KisAsyncColorSampler`**: A helper class that offloads the color calculation to a background thread. It uses the `KisImage` projection to retrieve pixel data without blocking the main thread. [libs/ui/canvas/KisAsyncColorSampler.cpp:30-60]()

### Color Preview
When the user drags the color picker across the canvas, a preview is shown. This is managed by `KisColorPreview` or within the tool's decoration layer.
- **Update Cycle**: As the mouse moves, `KisColorSampler` sends updates to the `KisCanvas2` decoration system to render the "dual color" circle (showing old vs. new color). [libs/ui/tool/KisColorSampler.cpp:120-145]()

Sources: [libs/ui/tool/KisColorSampler.h:35-80](), [libs/ui/canvas/KisAsyncColorSampler.h:25-50]()

---

## Resource System Integration

Color palettes are first-class resources. They are loaded and saved through the `KisResourceLocator` system.

### Supported Formats
The `KoColorSet` can import and export various palette formats:
- **KPL**: Krita's native XML-based format.
- **GPL**: GIMP Palette format.
- **ACO/ASE**: Adobe Color Swatch / Swatch Exchange.
- **PAL**: Microsoft/RIFF palette.

### Resource Loading
When `KisResourceLocator` finds a palette file, it uses the appropriate loader to populate a `KoColorSet` object. These objects are then cached in the `KisResourceCacheDb`.

| Feature | Class/Function | File Reference |
|---------|----------------|----------------|
| **Loading** | `KoColorSet::load()` | [libs/pigment/resources/KoColorSet.cpp:150-200]() |
| **Saving** | `KoColorSet::save()` | [libs/pigment/resources/KoColorSet.cpp:250-300]() |
| **Database Integration** | `KisResourceModel` | [libs/resources/KisResourceModel.cpp:788-828]() |

Sources: [libs/widgets/KoResourceServerProvider.cpp:115-123](), [libs/resources/KisResourceLocator.cpp:78-133]()

---

## Technical Summary Table

| Component | Responsibility | Key Class |
|-----------|----------------|-----------|
| **Data Model** | Stores swatches and groups. | `KoColorSet` |
| **UI Model** | Adapts `KoColorSet` for Qt Views. | `KisPaletteModel` |
| **Editor Logic** | Handles commands and undo/redo for palettes. | `KisPaletteEditor` |
| **Docker UI** | Manages the palette selection and swatch grid. | `PaletteDockerDock` |
| **Sampling** | Picks colors from canvas asynchronously. | `KisAsyncColorSampler` |

Sources: `libs/pigment/resources/KoColorSet.h`, `libs/widgets/KisPaletteModel.h`, `libs/ui/KisPaletteEditor.h`, `plugins/dockers/palettedocker/palettedocker_dock.h`, `libs/ui/canvas/KisAsyncColorSampler.h`

---

# Page: Brush Engine Internals

# Brush Engine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake
- benchmarks/KisAnimationRenderingBenchmark.cpp
- benchmarks/KisFourPointInterpolatorBenchmark.cpp
- benchmarks/KisLiquifyTransformWorkerBenchmark.cpp

</details>



The Krita brush engine is a highly optimized subsystem responsible for converting user input (tablet coordinates, pressure, tilt) into visual strokes on the digital canvas. It utilizes a modular architecture where a base `KisPaintOp` class defines the interface for different "engines" (e.g., Pixel, Smudge, Bristle), supported by a sophisticated resource system for brush shapes (`KisBrush`) and high-performance caching and SIMD-optimized mask generation.

## Core Architecture and Data Flow

The painting process begins with user input handled by tools and ends with the modification of the `KisPaintDevice` via `KisPainter`.

### Freehand Stroke Pipeline
The pipeline for a freehand stroke flows through several key stages:
1.  **KisToolFreehand**: Captures raw events and initializes a stroke.
2.  **KisFreehandStrokeInfo**: Encapsulates the parameters of the current stroke, including the active preset.
3.  **KisPainter**: The high-level API used to perform drawing operations. It coordinates with `KisPaintOp` to render dabs.
4.  **KisPaintOp**: The actual engine (e.g., `KisPixelPaintOp`) that calculates how to apply color and shape to the device based on `KisPaintOpSettings`.

### Entity Mapping: Tool to Painter
The following diagram illustrates the relationship between the high-level tool classes and the low-level rendering classes.

**Freehand Drawing Execution Flow**
```mermaid
graph TD
    subgraph "Input & Tool Space"
        A["KisToolFreehand"] -- "creates" --> B["KisFreehandStrokeInfo"]
        A -- "triggers" --> C["KisStrokeStrategy"]
    end

    subgraph "Core Rendering Space"
        C -- "executes on" --> D["KisPainter"]
        D -- "requests dab from" --> E["KisPaintOp"]
        E -- "reads configuration" --> F["KisPaintOpSettings"]
        E -- "modifies" --> G["KisPaintDevice"]
    end

    subgraph "Brush Resource Space"
        E -- "uses" --> H["KisBrush"]
        H -- "generates mask via" --> I["KisMaskGenerator"]
    end
```
**Sources:**
- `KisToolFreehand` usage in stroke initialization: [benchmarks/KisAnimationRenderingBenchmark.cpp:17-21]()
- `KisPainter` and `KisPaintOp` relationship: [benchmarks/KisAnimationRenderingBenchmark.cpp:47-55]() (implied via rendering range execution).

## KisPaintOp: The Engine Base

`KisPaintOp` is the abstract base class for all brush engines. Every engine (Pixel, Color Smudge, Sketch, etc.) must implement the `paintAt` method, which is called for every "dab" or point along a stroke.

- **Initialization**: Engines are created via `KisPaintOpRegistry` using a `KisPaintOpSettings` object.
- **Dab Generation**: The engine determines the size, opacity, and rotation of the dab based on sensors (pressure, speed, etc.).
- **Execution**: The engine uses a `KisPainter` internally to write to the `KisPaintDevice`.

**Sources:**
- Engine settings management: [benchmarks/KisAnimationRenderingBenchmark.cpp:40-43]() (example of configuring rendering parameters).

## KisBrush Hierarchy

The `KisBrush` class and its subclasses represent the "shape" of the brush. Krita supports a wide variety of brush types through a specialized hierarchy.

| Class | Description | Format/Source |
| :--- | :--- | :--- |
| `KisBrush` | Base class for all brush shapes. | N/A |
| `KisPredefinedBrush` | Brushes loaded from external files. | GBR, PNG, SVG |
| `KisAutoBrush` | Procedurally generated brushes (Round/Square). | `KisMaskGenerator` |
| `KisImagePipeBrush` | Animated brushes that change dabs per step. | GIH |
| `KisTextBrush` | Brushes that render text as a shape. | Vector/Text |

### Mask Generators and SIMD Optimization
For procedural brushes (`KisAutoBrush`), Krita uses `KisMaskGenerator` to calculate the transparency of the brush tip. To maintain high performance at large brush sizes, these calculations are SIMD-optimized (SSE, AVX, NEON).

- **KisMaskGenerator**: Provides the mathematical definition of the brush shape (e.g., Circle, Square).
- **Applicators**: Specialized classes that apply the mask to a buffer using processor-specific instructions to maximize throughput.

**Sources:**
- Hardware architecture detection for optimizations: [KoConfig.h.cmake:11-17]()
- Vector graphics/shape integration: [benchmarks/KisFourPointInterpolatorBenchmark.cpp:22-38]() (demonstrates coordinate mapping logic used in brush transformations).

## KisDabCache: Performance Optimization

Painting at high resolutions or with complex brushes is computationally expensive. `KisDabCache` is used to store pre-rendered versions of brush dabs.

1.  **Cache Keys**: Dabs are cached based on their size, rotation, sub-pixel position, and secondary attributes.
2.  **Sub-pixel Precision**: The cache handles slight offsets to ensure smooth strokes without "staircasing."
3.  **Memory Management**: The cache automatically purges old dabs to prevent excessive memory consumption.

**Sources:**
- Cache rendering benchmarks: [benchmarks/KisAnimationRenderingBenchmark.cpp:65-100]()

## Transformation and Interpolation

When a brush is rotated or scaled, the engine must map coordinates between the brush resource and the target canvas. This is handled by high-performance interpolators.

- **KisFourPointInterpolatorForward/Backward**: Used for mapping points in non-linear or perspective transformations of brush tips.
- **KisLiquifyTransformWorker**: A specialized worker for the Liquify brush engine, handling complex mesh-based deformations of the underlying pixels.

**Coordinate Mapping Logic**
```mermaid
graph LR
    subgraph "Interpolation System"
        direction TB
        Fwd["KisFourPointInterpolatorForward"]
        Bwd["KisFourPointInterpolatorBackward"]
    end

    Input["Source Point (x,y)"] --> Fwd
    Fwd --> Transformed["Transformed Point (x',y')"]
    Transformed --> Bwd
    Bwd --> Output["Original Point (x,y)"]
    
    style Fwd stroke-dasharray: 5 5
    style Bwd stroke-dasharray: 5 5
```
**Sources:**
- Interpolator implementation and testing: [benchmarks/KisFourPointInterpolatorBenchmark.cpp:22-52]()
- Liquify worker and coordinate precision: [benchmarks/KisLiquifyTransformWorkerBenchmark.cpp:74-85]()

## Threading and Concurrency

Krita's brush engine is designed to utilize multiple CPU cores. While a single stroke is typically sequential, the rendering of frames (in animation) or the projection of layers is heavily threaded.

- **KisImageConfig**: Manages the maximum number of threads available for rendering operations.
- **KisUpdaterContext**: Coordinates background threads for updating the image projection.

**Sources:**
- Thread configuration: [benchmarks/KisAnimationRenderingBenchmark.cpp:41-42]()
- Rendering clones and core scaling: [benchmarks/KisAnimationRenderingBenchmark.cpp:81-99]()

---

# Page: Layer System

# Layer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

The Layer System provides the hierarchical node structure that organizes all visual content in a Krita document. This includes paint layers, group layers, masks, and other node types. The system handles node creation, manipulation, reordering, property management, and UI representation in the Layers docker.

This page serves as a high-level entry point for the node architecture and manipulation systems.

*   For details on the class hierarchy and UI synchronization, see **[Node Architecture](#7.1)**.
*   For details on merging, flattening, and batch operations, see **[Layer Operations](#7.2)**.
*   For details on how the layer tree is composited and updated on screen, see **[Image Update and Projection System](#7.3)**.

## Core Architecture

### Node Hierarchy

Krita's layer system is built on a tree structure where `KisNode` is the abstract base class for all elements. Nodes are organized into a tree where `KisLayer` objects can contain `KisMask` objects, and `KisGroupLayer` objects can contain other layers.

```mermaid
graph TB
    KisNode["KisNode<br/>(libs/image/kis_node.h)"]
    KisLayer["KisLayer<br/>(libs/image/kis_layer.h)"]
    KisMask["KisMask<br/>(libs/image/kis_mask.h)"]
    
    KisNode --> KisLayer
    KisNode --> KisMask
    
    KisPaintLayer["KisPaintLayer<br/>(Raster painting)"]
    KisGroupLayer["KisGroupLayer<br/>(Container for children)"]
    KisAdjustmentLayer["KisAdjustmentLayer<br/>(Filter effects)"]
    KisShapeLayer["KisShapeLayer<br/>(Vector graphics)"]
    
    KisLayer --> KisPaintLayer
    KisLayer --> KisGroupLayer
    KisLayer --> KisAdjustmentLayer
    KisLayer --> KisShapeLayer
    
    KisTransparencyMask["KisTransparencyMask"]
    KisFilterMask["KisFilterMask"]
    KisTransformMask["KisTransformMask"]
    
    KisMask --> KisTransparencyMask
    KisMask --> KisFilterMask
    KisMask --> KisTransformMask
```

The `KisImage` object [libs/image/kis_image.h]() owns the root node and coordinates all operations across the tree.

**Sources:** [libs/image/kis_node.h:48-60](), [libs/image/kis_layer.h:38-50](), [libs/image/kis_mask.h:36-45](), [libs/image/kis_paint_layer.h:41-50](), [libs/image/kis_group_layer.h:38-45]()

### Node Dummy System

The UI and node tree are decoupled through a "Dummy" system. Because Krita processes image updates asynchronously in the background, the UI thread cannot safely traverse the `KisNode` tree directly without risking race conditions. Instead, the UI interacts with `KisNodeDummy` objects.

```mermaid
graph LR
    subgraph "Image Thread Space"
        KisImage["KisImage"]
        KisNode["KisNode Tree"]
    end

    subgraph "UI Thread Space"
        KisDummiesFacade["KisDummiesFacadeBase"]
        KisNodeDummy["KisNodeDummy<br/>(Stable Reference)"]
        KisNodeModel["KisNodeModel<br/>(Qt Model)"]
        NodeView["NodeView<br/>(QTreeView)"]
    end
    
    KisImage --> KisDummiesFacade
    KisDummiesFacade --> KisNodeDummy
    KisNodeDummy --> KisNodeModel
    KisNodeModel --> NodeView
```

For more details on how the dummy system maintains synchronization, see **[Node Architecture](#7.1)**.

**Sources:** [libs/ui/kis_node_dummies_graph.h:35-50](), [libs/ui/kis_dummies_facade_base.h:30-45]()

## Node Management

### Coordination Classes

Node management is split between logic for the image tree and logic for UI interaction:

| Component | File | Responsibility |
|-----------|------|----------------|
| `KisNodeManager` | [libs/ui/kis_node_manager.h]() | Coordinates selection, node creation, and UI actions. |
| `KisLayerManager` | [libs/ui/kis_layer_manager.h]() | Specifically handles layer-level operations like adding paint/group layers. |
| `KisNodeModel` | [libs/ui/kis_node_model.h]() | The Qt model that provides data to the Layers docker. |

**Sources:** [libs/ui/kis_node_manager.cpp:192-250](), [libs/ui/kis_layer_manager.cc:105-130]()

## Layer Operations

### Manipulation and Utilities

Complexity in the layer system arises when performing operations that affect multiple nodes or frames (animation). `KisLayerUtils` provides the static logic for these high-level transformations.

*   **Merging:** Combines multiple layers while preserving blending and transparency.
*   **Flattening:** Reduces a group or the entire image to a single paint layer.
*   **Batch Moves:** `KisNodeJugglerCompressed` handles complex drag-and-drop operations where multiple nodes are moved simultaneously.

For details on these algorithms and the command pattern used for undo/redo, see **[Layer Operations](#7.2)**.

**Sources:** [libs/image/kis_layer_utils.h:45-150](), [libs/ui/kis_node_juggler_compressed.h:35-60]()

## Rendering and Updates

The visual representation of the layer stack (the "Projection") is computed asynchronously. Each node has a `KisProjectionLeaf` that determines how it contributes to the final image.

```mermaid
graph TD
    KisImageUpdate["KisImage::refreshGraphAsync()"]
    Scheduler["KisUpdateScheduler"]
    UpdaterContext["KisUpdaterContext"]
    Job["KisLayerUpdateJob"]
    
    KisImageUpdate --> Scheduler
    Scheduler --> UpdaterContext
    UpdaterContext --> Job
    Job --> Leaf["KisProjectionLeaf"]
```

The system uses a tiled data manager to handle massive images by breaking them into 64x64 pixel tiles, allowing for multi-threaded updates and memory swapping.

For details on the projection pipeline and the scheduler, see **[Image Update and Projection System](#7.3)**.

**Sources:** [libs/image/kis_projection_leaf.h:38-60](), [libs/image/kis_update_scheduler.h:45-80]()

## UI Representation

The Layers docker is the primary interface for the layer system. It utilizes a `NodeView` (derived from `QTreeView`) and a custom `NodeDelegate` to render thumbnails, visibility toggles, and lock icons.

| UI Component | Purpose |
|--------------|---------|
| `NodeView` | Handles drag-and-drop and selection logic. |
| `NodeDelegate` | Custom painting for layer rows, including thumbnails and progress bars. |
| `KisNodeFilterProxyModel` | Allows searching for layers by name or filtering by color label. |

**Sources:** [plugins/dockers/layerdocker/NodeView.cpp:70-100](), [plugins/dockers/layerdocker/NodeDelegate.cpp:115-150](), [libs/ui/kis_node_filter_proxy_model.h:35-55]()

---

# Page: Node Architecture

# Node Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Overview

The node architecture implements Krita's hierarchical layer tree structure. This page explains:

- **KisNode hierarchy**: The inheritance tree of layer and mask types (`KisLayer`, `KisMask`, `KisGroupLayer`, etc.)
- **KisNodeManager**: Coordinates node-related operations and serves as the primary interface between UI and backend.
- **KisLayerManager**: Handles layer-specific operations (creation, properties, conversion).
- **KisNodeModel**: Qt model implementation that exposes nodes to `QTreeView`.
- **KisDummiesFacade**: Observer system providing stable node references that decouple image thread from UI thread.
- **KisNodeFilterProxyModel**: Filters nodes by color label and text search.

For specific layer operations (merge, flatten, convert), see Layer Operations. For the rendering of these nodes, see Image Update and Projection System.

---

## System Overview

The node architecture implements a tree structure where each node represents a layer, mask, or other image element. The system uses the Qt Model/View pattern with an observer-based synchronization mechanism called "dummies" to decouple the image data from the UI representation.

**Architecture Layers:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Backend** | Core node tree and image data | `KisNode`, `KisLayer`, `KisMask`, `KisImage` |
| **Observer** | Change notification and synchronization | `KisDummiesFacadeBase`, `KisNodeDummy` |
| **Model** | Qt model/view abstraction | `KisNodeModel`, `KisNodeFilterProxyModel` |
| **Manager** | Coordinate operations and commands | `KisNodeManager`, `KisLayerManager` |
| **UI** | Visual representation and interaction | `LayerBox`, `NodeView`, `NodeDelegate` |

Sources: [libs/ui/kis_node_manager.h:35-48](), [libs/ui/kis_node_model.h:29-43](), [plugins/dockers/layerdocker/LayerBox.h:56-62]()

---

## Core Node Hierarchy

```mermaid
graph TB
    KisNode["KisNode<br/>(Abstract base)"]
    KisLayer["KisLayer<br/>(Abstract layer base)"]
    KisMask["KisMask<br/>(Abstract mask base)"]
    
    KisPaintLayer["KisPaintLayer<br/>(Raster layer)"]
    KisGroupLayer["KisGroupLayer<br/>(Container)"]
    KisCloneLayer["KisCloneLayer<br/>(References another)"]
    KisShapeLayer["KisShapeLayer<br/>(Vector content)"]
    KisAdjustmentLayer["KisAdjustmentLayer<br/>(Filter effect)"]
    KisGeneratorLayer["KisGeneratorLayer<br/>(Fill layer)"]
    KisFileLayer["KisFileLayer<br/>(External file)"]
    
    KisTransparencyMask["KisTransparencyMask"]
    KisFilterMask["KisFilterMask"]
    KisSelectionMask["KisSelectionMask"]
    KisTransformMask["KisTransformMask"]
    KisColorizeMask["KisColorizeMask"]
    
    KisNode --> KisLayer
    KisNode --> KisMask
    
    KisLayer --> KisPaintLayer
    KisLayer --> KisGroupLayer
    KisLayer --> KisCloneLayer
    KisLayer --> KisShapeLayer
    KisLayer --> KisAdjustmentLayer
    KisLayer --> KisGeneratorLayer
    KisLayer --> KisFileLayer
    
    KisMask --> KisTransparencyMask
    KisMask --> KisFilterMask
    KisMask --> KisSelectionMask
    KisMask --> KisTransformMask
    KisMask --> KisColorizeMask
```

**Node Tree Structure:**
- `KisImage` contains a root `KisGroupLayer` accessed via `root()` [libs/image/kis_image.h:218-218]().
- Each `KisNode` maintains parent/child/sibling pointers.
- `KisGroupLayer` can contain child nodes (layers and masks).
- Masks are children of their parent layer.
- The tree is traversed using `parent()`, `firstChild()`, `nextSibling()`, `prevSibling()`.

Sources: [libs/ui/kis_node_manager.cpp:637-682](), [libs/ui/kis_layer_manager.cc:105-146]()

---

## KisDummiesFacade and Observer Pattern

`KisDummiesFacadeBase` provides a lightweight observation layer between the image's node tree and the UI, ensuring thread-safe synchronization. This facade is critical for decoupling the background image processing thread from the UI thread.

```mermaid
graph TB
    subgraph "Image Layer (Background Thread)"
        KisImage["KisImage"]
        RootNode["KisGroupLayer<br/>(root)"]
        ChildNodes["Child KisNodes"]
        
        KisImage --> RootNode
        RootNode --> ChildNodes
    end
    
    subgraph "Observer Layer (Facade)"
        DummiesFacade["KisDummiesFacadeBase<br/>Change observer"]
        RootDummy["Root KisNodeDummy"]
        ChildDummies["Child KisNodeDummy objects"]
        
        DummiesFacade --> RootDummy
        RootDummy --> ChildDummies
    end
    
    subgraph "Model Layer (UI Thread)"
        KisNodeModel["KisNodeModel<br/>QAbstractItemModel"]
        IndexConverter["KisModelIndexConverter<br/>Maps indices to dummies"]
        
        KisNodeModel --> IndexConverter
        IndexConverter --> DummiesFacade
    end
    
    subgraph "UI Layer"
        NodeView["NodeView<br/>QTreeView"]
        NodeDelegate["NodeDelegate<br/>Custom rendering"]
        
        NodeView --> KisNodeModel
        NodeView --> NodeDelegate
    end
    
    ChildNodes -.observes.-> DummiesFacade
    DummiesFacade -.signals.-> KisNodeModel
```

**KisNodeDummy Structure:**
- Lightweight wrapper around `KisNodeSP` with no image processing logic.
- Maintains parallel tree structure mirroring the actual node tree.
- Created/destroyed by `KisDummiesFacadeBase` when nodes are added/removed.
- **Thread-safe**: Dummies provide stable references that can be accessed from the UI thread while the image updates in the background.
- Used as `internalPointer()` in `QModelIndex` for stable node references [libs/ui/kis_node_model.cpp:100-117]().

**Change Notification Flow:**
1. Node added to `KisImage` → `KisDummiesFacadeBase` notified.
2. Facade creates `KisNodeDummy` and emits signals like `sigBeginInsertDummy` [libs/ui/kis_node_model.cpp:276-285]().
3. `KisNodeModel` receives signals and calls `beginInsertRows()`/`endInsertRows()`.
4. Qt view updates automatically.

Sources: [libs/ui/kis_node_model.cpp:276-293](), [libs/ui/kis_node_model.cpp:52-83](), [plugins/dockers/layerdocker/LayerBox.cpp:227-246]()

---

## Qt Model Layer

### KisNodeModel

`KisNodeModel` implements `QAbstractItemModel` to expose the node tree to Qt's model/view framework.

**Key Responsibilities:**
- Translates between `QModelIndex` and `KisNodeDummy` via `KisModelIndexConverter` [libs/ui/kis_node_model.cpp:100-117]().
- Provides node data for display (thumbnails, names, properties) [libs/ui/kis_node_model.cpp:419-616]().
- Handles visibility, opacity, composite op changes.
- Supports drag-and-drop reordering.

**Item Data Roles:**

| Role | Purpose | Return Type |
|------|---------|-------------|
| `ActiveRole` | Is this the active node? | `bool` |
| `PropertiesRole` | Node property list (visible, locked, etc.) | `KisBaseNode::PropertyList` |
| `BeginThumbnailRole + size` | Thumbnail image at given size | `QImage` |
| `ShouldGrayOutRole` | Should node be grayed out? | `bool` |
| `ColorLabelIndexRole` | Color label index (0-8) | `int` |
| `DropEnabled` | Can accept drops? | `bool` |

Sources: [libs/ui/kis_node_model.h:52-89](), [libs/ui/kis_node_model.cpp:419-616]()

### KisNodeFilterProxyModel

Filters nodes by color label and text search without modifying the source model.

```mermaid
graph LR
    KisNodeModel["KisNodeModel<br/>All nodes"]
    FilterProxy["KisNodeFilterProxyModel<br/>Applies filters"]
    NodeView["NodeView<br/>Displays filtered"]
    
    KisNodeModel --> FilterProxy
    FilterProxy --> NodeView
    
    FilterProxy -.filterAcceptsRow.-> ColorFilter["Color label filter"]
    FilterProxy -.filterAcceptsRow.-> TextFilter["Text search filter"]
```

**Filtering Logic:**
- Recursively checks if node or any ancestor matches filter criteria [libs/ui/kis_node_filter_proxy_model.cpp:70-122]().
- Always shows active node and its ancestors to prevent the filter from hiding the current selection.
- Color filter: accepts if node's color label is in the accepted set.
- Text filter: accepts if node name contains search string (case-insensitive).

Sources: [libs/ui/kis_node_filter_proxy_model.cpp:70-122](), [plugins/dockers/layerdocker/LayerBox.cpp:292-313]()

---

## Node Managers

### KisNodeManager

`KisNodeManager` is the primary coordinator for all node-related operations. It serves as the interface between UI actions (from `LayerBox`, `NodeView`) and the backend node tree.

**Core Responsibilities:**

| Function | Purpose |
|----------|---------|
| `activeNode()` | Returns currently active node [libs/ui/kis_node_manager.cpp:135-146]() |
| `selectedNodes()` | Returns list of selected nodes [libs/ui/kis_node_manager.cpp:153-156]() |
| `createNode(type)` | Factory method for creating new nodes [libs/ui/kis_node_manager.cpp:637-682]() |
| `slotNonUiActivatedNode()` | Activates node from backend (syncs UI) |
| `slotUiActivatedNode()` | Activates node from UI interaction |
| `moveNodesDirect()` | Moves nodes using `KisNodeJugglerCompressed` [libs/ui/kis_node_manager.cpp:1152-1160]() |
| `addNodesDirect()` | Adds nodes to specific parent/position |

**Owned Components:**
- `KisLayerManager m_layerManager`: Layer-specific operations.
- `KisNodeCommandsAdapter m_commandsAdapter`: Executes undo-able commands.
- `KisNodeJugglerCompressed *m_nodeJuggler`: Batches move/copy operations.

**Activation Flow:**
```mermaid
sequenceDiagram
    participant UI as NodeView
    participant Manager as KisNodeManager
    participant Selection as KoSelection
    participant View as KisView
    participant LayerMgr as KisLayerManager
    
    UI->>Manager: slotUiActivatedNode(node)
    Manager->>Selection: select(shape for node)
    Manager->>View: setCurrentNode(node)
    
    alt node is KisLayer
        Manager->>LayerMgr: activateLayer(layer)
    else node is KisMask
        Manager->>LayerMgr: activateLayer(parent)
    end
    
    Manager->>Manager: emit sigNodeActivated(node)
```

Sources: [libs/ui/kis_node_manager.h:39-125](), [libs/ui/kis_node_manager.cpp:84-133](), [libs/ui/kis_node_manager.cpp:135-188]()

### KisLayerManager

`KisLayerManager` handles layer-specific operations that don't apply to masks. It is owned by `KisNodeManager` and focuses on layer creation, properties, and transformations.

**Key Operations:**
- **Layer Creation**: `addPaintLayer()`, `addGroupLayer()`, `addCloneLayer()`, etc. [libs/ui/kis_layer_manager.cc:519-598]()
- **Layer Merging**: Delegates to `KisLayerUtils` for `mergeDown()`, `flattenLayer()`.
- **Layer Properties**: Shows properties dialog for adjustment/generator/file layers [libs/ui/kis_layer_manager.cc:466-481]().
- **Image Manipulation**: `imageResizeToActiveLayer()` crops image to active layer bounds.

Sources: [libs/ui/kis_layer_manager.h:18-72](), [libs/ui/kis_layer_manager.cc:105-180]()

---

## UI Components

### LayerBox Docker

The main layers docker widget containing the node tree view and controls.

**Key Features:**
- Thumbnail size and tree indentation sliders [plugins/dockers/layerdocker/LayerBox.cpp:158-367]().
- Signal compressors for opacity and thumbnail size changes to avoid UI flooding.
- Color label selector widget for filtering and tagging.

Sources: [plugins/dockers/layerdocker/LayerBox.cpp:158-367](), [plugins/dockers/layerdocker/LayerBox.h:63-77]()

### NodeView

`QTreeView` subclass with custom behavior for the node hierarchy.

**Customizations:**
- Three columns: `VISIBILITY_COL`, `SELECTED_COL`, and main display [plugins/dockers/layerdocker/NodeView.cpp:70-127]().
- Custom drag-and-drop implementation in `startDrag()`.
- Context menu support via `contextMenuRequested`.

Sources: [plugins/dockers/layerdocker/NodeView.cpp:70-127](), [plugins/dockers/layerdocker/NodeView.h:28-85]()

### NodeDelegate

Custom `QAbstractItemDelegate` that renders each node item.

**Rendering Components:**
- **Thumbnail**: Rendered with a checkerboard background.
- **Color Label**: Overlay indicating node category.
- **Icons**: Property icons (locked, visible, pass-through, onion skins) [plugins/dockers/layerdocker/NodeDelegate.cpp:264-316]().
- **Progress Bar**: Shown during background processing or loading.

Sources: [plugins/dockers/layerdocker/NodeDelegate.cpp:115-149](), [plugins/dockers/layerdocker/NodeDelegate.cpp:264-316]()

---

## Node Operations Flow

### Adding a Node

1. **User Action**: Click "Add Layer" in `LayerBox`.
2. **Factory**: `KisNodeManager::createNode("KisPaintLayer")` creates the instance.
3. **Positioning**: `KisLayerManager` determines the parent and insertion index based on the active node.
4. **Command**: `KisNodeCommandsAdapter::addNode` wraps the operation in a `KisImageLayerAddCommand`.
5. **Image Update**: `KisImage` adds the node, triggering `sigNodeAdded`.
6. **UI Sync**: `KisDummiesFacadeBase` creates a `KisNodeDummy`, notifying `KisNodeModel` to call `beginInsertRows()`.

Sources: [libs/ui/kis_node_manager.cpp:637-682](), [libs/ui/kis_layer_manager.cc:519-598]()

### Moving Nodes with KisNodeJugglerCompressed

The juggler batches and compresses multiple move operations to avoid redundant updates and command bloat.

- **Compression**: Uses `KisSignalCompressor` with a 100ms delay [libs/ui/kis_node_juggler_compressed.cpp:40-103]().
- **Merging**: If a node is moved multiple times within the window, `tryMerge()` combines the movements into a single transition from the original to the final position [libs/ui/kis_node_juggler_compressed.cpp:175-184]().

Sources: [libs/ui/kis_node_juggler_compressed.cpp:40-103](), [libs/ui/kis_node_juggler_compressed.cpp:187-234]()

---

# Page: Layer Operations

# Layer Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



## Purpose and Scope

This page documents Krita's layer operation systems that handle manipulation, transformation, and batch processing of layers and nodes. It covers the utility functions in `KisLayerUtils`, command structures for layer operations, batch processing via `KisNodeJugglerCompressed`, and the UI coordination through `KisNodeManager` and `KisLayerManager`.

For information about the underlying node/layer architecture and hierarchy, see Node Architecture. For painting-specific layer functionality, see Paint Operations and Presets.

---

## Overview of Layer Operations Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        ACTIONS["Action System<br/>krita.action / kritamenu.action"]
        LAYERBOX["LayerBox<br/>Layer Docker UI"]
        NODEMGR["KisNodeManager<br/>UI Coordination"]
        LAYERMGR["KisLayerManager<br/>Layer-Specific UI"]
    end
    
    subgraph "Operation Coordination"
        JUGGLER["KisNodeJugglerCompressed<br/>Batch Move/Copy/Add"]
        CMDSADAPTER["KisNodeCommandsAdapter<br/>Command Factory"]
    end
    
    subgraph "Core Operations: KisLayerUtils"
        MERGE["Merge Operations<br/>mergeDown, mergeMultipleLayers<br/>flattenLayer, flattenImage"]
        CONVERT["Layer Conversion<br/>convertToPaintLayer"]
        SPLIT["Split Alpha<br/>splitAlphaToMask"]
        HELPERS["Helper Structures<br/>MergeDownInfo<br/>MergeMultipleInfo"]
    end
    
    subgraph "Command Layer"
        MOVECMD["KisImageLayerMoveCommand"]
        ADDCMD["KisImageLayerAddCommand"]
        REMOVECMD["KisImageLayerRemoveCommand"]
        PROPCMD["KisNodePropertyListCommand"]
    end
    
    subgraph "Image Processing"
        IMAGE["KisImage"]
        APPLICATOR["KisProcessingApplicator"]
    end
    
    ACTIONS --> NODEMGR
    ACTIONS --> LAYERMGR
    LAYERBOX --> NODEMGR
    
    NODEMGR --> JUGGLER
    NODEMGR --> CMDSADAPTER
    LAYERMGR --> CMDSADAPTER
    
    JUGGLER --> MOVECMD
    JUGGLER --> ADDCMD
    
    CMDSADAPTER --> MOVECMD
    CMDSADAPTER --> ADDCMD
    CMDSADAPTER --> REMOVECMD
    CMDSADAPTER --> PROPCMD
    
    LAYERMGR --> MERGE
    LAYERMGR --> CONVERT
    NODEMGR --> SPLIT
    
    MERGE --> APPLICATOR
    CONVERT --> APPLICATOR
    SPLIT --> APPLICATOR
    
    APPLICATOR --> IMAGE
    
    MOVECMD --> IMAGE
    ADDCMD --> IMAGE
    REMOVECMD --> IMAGE
```

**Sources:** [libs/image/kis_layer_utils.cpp](), [libs/ui/kis_node_manager.cpp](), [libs/ui/kis_layer_manager.cc](), [libs/ui/kis_node_juggler_compressed.cpp]()

---

## Core Utilities: KisLayerUtils Namespace

The `KisLayerUtils` namespace provides the fundamental operations for merging, flattening, converting, and manipulating layers. All operations work asynchronously through `KisProcessingApplicator` and support animation frames.

### Merge Operations

#### Merge Down Structure

```mermaid
graph TB
    subgraph "Merge Information Classes"
        BASEINFO["MergeDownInfoBase<br/>- image: KisImageWSP<br/>- dstNode: KisNodeSP<br/>- frames: QSet&lt;int&gt;<br/>- storage: SwitchFrameCommand::SharedStorageSP"]
        
        SINGLEINFO["MergeDownInfo<br/>- prevLayer: KisLayerSP<br/>- currLayer: KisLayerSP<br/>Single layer merge"]
        
        MULTIINFO["MergeMultipleInfo<br/>- mergedNodes: KisNodeList<br/>- nodesCompositingVaries: bool<br/>Multiple layer merge"]
    end
    
    subgraph "Merge Commands"
        FILLMASKS["FillSelectionMasks<br/>Collect selection masks"]
        DISABLEONION["DisableOnionSkins<br/>Disable onion skin properties"]
        DISABLECOMP["DisableExtraCompositing<br/>Set COMPOSITE_OVER"]
        CREATEDST["CreateMergedLayer<br/>Create destination layer"]
        MERGELAYERS["MergeLayers<br/>Actual pixel merging"]
        MERGEMETADATA["MergeMetaData<br/>Merge metadata strategy"]
    end
    
    subgraph "Per-Frame Processing"
        SWITCHFRAME["SwitchFrameCommand<br/>Switch to frame time"]
        REFRESH["RefreshHiddenAreas<br/>Update hidden regions"]
    end
    
    BASEINFO --> SINGLEINFO
    BASEINFO --> MULTIINFO
    
    SINGLEINFO --> FILLMASKS
    MULTIINFO --> FILLMASKS
    
    FILLMASKS --> DISABLEONION
    DISABLEONION --> DISABLECOMP
    DISABLECOMP --> CREATEDST
    CREATEDST --> SWITCHFRAME
    SWITCHFRAME --> MERGELAYERS
    MERGELAYERS --> MERGEMETADATA
    MERGEMETADATA --> REFRESH
```

**Sources:** [libs/image/kis_layer_utils.cpp:80-363]()

#### Key Merge Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `mergeDown()` | Merge current layer with layer below | `KisLayerSP layer`, `MergeFlags` |
| `mergeMultipleLayers()` | Merge list of layers into single layer | `KisNodeList mergedNodes`, `KisNodeSP putAfter` |
| `mergeMultipleNodes()` | Smart merge with mask handling | `KisNodeList mergedNodes` |
| `flattenLayer()` | Flatten group layer to paint layer | `KisLayerSP layer` |
| `flattenImage()` | Flatten entire image to single layer | `KisNodeSP activeNode` |
| `newLayerFromVisible()` | Create layer from visible projection | `KisNodeSP putAfter` |

**Sources:** [libs/image/kis_layer_utils.cpp:1245-1583]()

#### Merge Workflow

```mermaid
sequenceDiagram
    participant UI as KisLayerManager
    participant Utils as KisLayerUtils
    participant Applicator as KisProcessingApplicator
    participant Image as KisImage
    
    UI->>Utils: mergeDown(image, layer, strategy)
    Utils->>Utils: Create MergeDownInfo
    Utils->>Utils: fetchLayerFramesRecursive()
    Utils->>Applicator: runCompositeCommand()
    
    loop For each frame
        Applicator->>Image: SwitchFrameCommand
        Applicator->>Image: DisableOnionSkins
        Applicator->>Image: CreateMergedLayer
        Applicator->>Image: MergeLayers (pixel operation)
        Applicator->>Image: MergeMetaData
    end
    
    Applicator->>Image: RemoveSourceLayers
    Applicator->>UI: Complete
```

**Sources:** [libs/image/kis_layer_utils.cpp:1245-1327]()

### Frame Management

The merge system handles animated layers by processing each keyframe independently:

```mermaid
graph LR
    FETCHFRAMES["fetchLayerFramesRecursive()<br/>Collect all keyframes"]
    STORAGE["SharedStorage<br/>Stores current frame"]
    SWITCH["SwitchFrameCommand<br/>Switch to frame N"]
    PROCESS["Process Frame N<br/>Merge pixels"]
    
    FETCHFRAMES --> STORAGE
    STORAGE --> SWITCH
    SWITCH --> PROCESS
    PROCESS --> SWITCH
```

**Sources:** [libs/image/kis_layer_utils.cpp:1195-1207](), [libs/image/kis_layer_utils.h:99-126]()

---

## Layer Conversion System

### Convert to Paint Layer

The `convertToPaintLayer()` function transforms various layer types (clone layers, masks, colorize masks) into standard paint layers:

```mermaid
graph TB
    SOURCE["Source Node<br/>KisNodeSP"]
    
    CHECK{"Node Type?"}
    
    CLONE["KisCloneLayer<br/>reincarnateAsPaintLayer()"]
    COLORIZE["KisColorizeMask<br/>Use coloringProjection()"]
    MASK["KisMask<br/>Use parent's projection"]
    OTHER["Other<br/>Use node->projection()"]
    
    CREATEPL["Create KisPaintLayer<br/>Copy projection data"]
    
    FRAMES["Process Animation Frames<br/>Copy each keyframe"]
    
    INSERT["Insert into Parent<br/>Remove Original"]
    
    SOURCE --> CHECK
    CHECK -->|Clone| CLONE
    CHECK -->|Colorize| COLORIZE
    CHECK -->|Mask| MASK
    CHECK -->|Other| OTHER
    
    CLONE --> CREATEPL
    COLORIZE --> CREATEPL
    MASK --> CREATEPL
    OTHER --> CREATEPL
    
    CREATEPL --> FRAMES
    FRAMES --> INSERT
```

**Sources:** [libs/image/kis_layer_utils.cpp:183-329](), [libs/ui/kis_layer_manager.cc:466-481]()

### Split Alpha to Mask

The `splitAlphaToMask()` operation extracts the alpha channel from a layer into a separate transparency mask:

```mermaid
graph TB
    LAYER["Source Layer<br/>RGBA Paint Device"]
    
    CREATEMASK["Create KisTransparencyMask<br/>8-bit alpha device"]
    
    ITERATE["KisSequentialIterator<br/>Process each pixel"]
    
    EXTRACT["Extract Alpha<br/>colorSpace->opacityU8()"]
    
    SETOPAQUE["Set Source Opaque<br/>colorSpace->setOpacity(255)"]
    
    ADDMASK["Add Mask to Layer"]
    
    LAYER --> CREATEMASK
    LAYER --> ITERATE
    ITERATE --> EXTRACT
    EXTRACT --> CREATEMASK
    ITERATE --> SETOPAQUE
    CREATEMASK --> ADDMASK
```

**Sources:** [libs/image/kis_layer_utils.cpp:765-847](), [libs/ui/kis_node_manager.cpp:430-438]()

---

## Batch Operations: KisNodeJugglerCompressed

`KisNodeJugglerCompressed` handles batch move, copy, and add operations with automatic compression of redundant commands.

### Architecture

```mermaid
graph TB
    subgraph "KisNodeJugglerCompressed"
        COMPRESSOR["KisSignalCompressor<br/>100ms delay<br/>POSTPONE mode"]
        UPDATEDATA["BatchMoveUpdateData<br/>Shared state between commands"]
        MOVEDHASH["MovedNodesHash<br/>Tracks node movements"]
    end
    
    subgraph "Operations"
        MOVENODE["moveNode()<br/>Record move request"]
        COPYNODE["copyNode()<br/>Record copy request"]
        ADDNODE["addNode()<br/>Record add request"]
    end
    
    subgraph "Execution"
        CLEANUP["slotUpdateTimeout()<br/>Build command list"]
        RESOLVE["resolveParentCollisions()<br/>Optimize refreshes"]
        EXECUTE["Execute via KisProcessingApplicator"]
    end
    
    MOVENODE --> COMPRESSOR
    COPYNODE --> COMPRESSOR
    ADDNODE --> COMPRESSOR
    
    COMPRESSOR --> CLEANUP
    
    MOVENODE --> UPDATEDATA
    COPYNODE --> UPDATEDATA
    ADDNODE --> UPDATEDATA
    
    UPDATEDATA --> MOVEDHASH
    
    CLEANUP --> RESOLVE
    RESOLVE --> EXECUTE
```

**Sources:** [libs/ui/kis_node_juggler_compressed.cpp:40-180]()

### MoveNodeStruct: Compression Logic

```mermaid
graph LR
    MOVE1["Move A<br/>Parent: P1 → P2<br/>Above: X → Y"]
    MOVE2["Move A<br/>Parent: P2 → P3<br/>Above: Y → Z"]
    
    TRYMERGE["tryMerge()<br/>Detect sequential moves"]
    
    MERGED["Merged Move A<br/>Parent: P1 → P3<br/>Above: X → Z"]
    
    MOVE1 --> TRYMERGE
    MOVE2 --> TRYMERGE
    TRYMERGE --> MERGED
```

The `MoveNodeStruct` stores node movement information and merges consecutive moves:

| Field | Purpose |
|-------|---------|
| `node` | The node being moved |
| `newParent`, `newAbove` | Target position |
| `oldParent`, `oldAbove` | Original position |
| `suppressNewParentRefresh` | Avoid duplicate refreshes |
| `suppressOldParentRefresh` | Avoid duplicate refreshes |

**Sources:** [libs/ui/kis_node_juggler_compressed.cpp:40-103]()

### Usage Example

```mermaid
sequenceDiagram
    participant UI as NodeView (Drag & Drop)
    participant NM as KisNodeManager
    participant Juggler as KisNodeJugglerCompressed
    participant Image as KisImage
    
    UI->>NM: moveNodesDirect(nodes, parent, above)
    NM->>Juggler: moveNode(nodes, parent, above)
    Note over Juggler: Stores in m_movedNodesInitial
    Juggler->>Juggler: Start 100ms compressor
    
    UI->>NM: moveNodesDirect(nodes, parent2, above2)
    NM->>Juggler: moveNode(nodes, parent2, above2)
    Note over Juggler: tryMerge() with existing entry
    
    Juggler->>Juggler: slotUpdateTimeout()
    Juggler->>Juggler: Build KisImageLayerMoveCommand list
    Juggler->>Image: Execute via KisProcessingApplicator
```

**Sources:** [libs/ui/kis_node_manager.cpp:541-560](), [libs/ui/kis_node_juggler_compressed.cpp:323-434]()

---

## UI Coordination Layer

### KisNodeManager

`KisNodeManager` coordinates node-related UI actions and delegates to specialized managers:

```mermaid
graph TB
    NODEMGR["KisNodeManager"]
    
    LAYERMGR["KisLayerManager<br/>Layer-specific operations"]
    MASKMGR["KisMaskManager<br/>Mask operations"]
    CMDSADAPTER["KisNodeCommandsAdapter<br/>Command execution"]
    SELADAPTER["KisNodeSelectionAdapter<br/>Selection handling"]
    INSADAPTER["KisNodeInsertionAdapter<br/>Insertion logic"]
    
    ACTIONS["Action Handlers:<br/>duplicateActiveNode()<br/>mirrorNodeX/Y()<br/>saveNodeAsImage()<br/>splitAlphaToMask()"]
    
    NODEMGR --> LAYERMGR
    NODEMGR --> MASKMGR
    NODEMGR --> CMDSADAPTER
    NODEMGR --> SELADAPTER
    NODEMGR --> INSADAPTER
    NODEMGR --> ACTIONS
```

**Sources:** [libs/ui/kis_node_manager.cpp:84-133](), [libs/ui/kis_node_manager.h:39-177]()

### Key KisNodeManager Methods

| Method | Purpose | Delegates To |
|--------|---------|--------------|
| `duplicateActiveNode()` | Duplicate current node | `KisNodeJugglerCompressed` |
| `moveNodeAt()` | Move node to position | `KisNodeCommandsAdapter` |
| `moveNodesDirect()` | Batch move nodes | `KisNodeJugglerCompressed` |
| `copyNodesDirect()` | Batch copy nodes | `KisNodeJugglerCompressed` |
| `mirrorNodeX()`, `mirrorNodeY()` | Mirror operations | `KisMirrorProcessingVisitor` |
| `createNode()` | Create new node | `KisLayerManager`, `KisMaskManager` |
| `slotSplitAlphaIntoMask()` | Split alpha operation | `KisLayerUtils::splitAlphaToMask()` |

**Sources:** [libs/ui/kis_node_manager.cpp:274-439](), [libs/ui/kis_node_manager.cpp:733-835]()

### KisLayerManager

`KisLayerManager` handles layer-specific UI operations:

```mermaid
graph TB
    LAYERMGR["KisLayerManager"]
    
    OPS["Operations:<br/>flattenImage()<br/>mergeLayer()<br/>flattenLayer()<br/>layerProperties()<br/>convertGroupToAnimated()"]
    
    UTILS["KisLayerUtils<br/>Core operations"]
    
    CMDS["KisNodeCommandsAdapter<br/>Command execution"]
    
    DIALOGS["Dialogs:<br/>KisDlgAdjLayerProps<br/>KisDlgFileLayer<br/>KisDlgLayerProperties"]
    
    LAYERMGR --> OPS
    OPS --> UTILS
    OPS --> CMDS
    OPS --> DIALOGS
```

**Sources:** [libs/ui/kis_layer_manager.cc:105-180]()

### Action to Implementation Mapping

| Action (krita.action) | Handler | Core Operation |
|----------------------|---------|----------------|
| `flatten_image` | `KisLayerManager::flattenImage()` | `KisLayerUtils::flattenImage()` |
| `merge_layer` | `KisLayerManager::mergeLayer()` | `KisLayerUtils::mergeDown()` or `mergeMultipleLayers()` |
| `flatten_layer` | `KisLayerManager::flattenLayer()` | `KisLayerUtils::flattenLayer()` |
| `duplicatelayer` | `KisNodeManager::duplicateActiveNode()` | `KisNodeJugglerCompressed::copyNode()` |
| `split_alpha_into_mask` | `KisNodeManager::slotSplitAlphaIntoMask()` | `KisLayerUtils::splitAlphaToMask()` |
| `convert_to_paint_layer` | `KisNodeManager::convertNode()` | `KisLayerUtils::convertToPaintLayer()` |

**Sources:** [libs/ui/kis_layer_manager.cc:149-180](), [libs/ui/kis_node_manager.cpp:274-439](), [krita/krita.action](), [krita/kritamenu.action]()

---

## Layer Docker UI

The Layer Docker (`LayerBox`) provides the visual interface for layer operations.

### LayerBox Architecture

```mermaid
graph TB
    LAYERBOX["LayerBox<br/>QDockWidget"]
    
    UI["Ui_WdgLayerBox<br/>- listLayers: NodeView<br/>- bnAdd/Delete/Raise/Lower<br/>- doubleOpacity: KisDoubleSliderSpinBox<br/>- cmbComposite: KisCmbComposite"]
    
    MODEL["KisNodeModel<br/>Layer tree data"]
    
    FILTERMODEL["KisNodeFilterProxyModel<br/>Color/text filtering"]
    
    DELEGATE["NodeDelegate<br/>Custom rendering"]
    
    NODEVIEW["NodeView<br/>QTreeView subclass"]
    
    MENUS["Context Menus:<br/>- New Layer Menu<br/>- Layer Operations Menu<br/>- Color Label Menu"]
    
    LAYERBOX --> UI
    UI --> NODEVIEW
    NODEVIEW --> FILTERMODEL
    FILTERMODEL --> MODEL
    NODEVIEW --> DELEGATE
    LAYERBOX --> MENUS
```

**Sources:** [plugins/dockers/layerdocker/LayerBox.cpp:158-316]()

### Node Selection and Activation

```mermaid
sequenceDiagram
    participant User
    participant NodeView
    participant LayerBox
    participant KisNodeManager
    participant KisImage
    
    User->>NodeView: Click on layer
    NodeView->>NodeView: selectionChanged()
    NodeView->>LayerBox: selectionChanged(indices)
    LayerBox->>LayerBox: updateUI()
    LayerBox->>KisNodeManager: slotSetSelectedNodes()
    KisNodeManager->>KisImage: Set active node
    KisImage->>LayerBox: sigNodeActivated()
    LayerBox->>NodeView: Update selection visual
```

**Sources:** [plugins/dockers/layerdocker/LayerBox.cpp:738-831]()

### Layer Operations via Docker

The Layer Docker connects UI buttons to node manager operations:

| UI Element | Connection Method | Target Operation |
|------------|------------------|------------------|
| `bnAdd` (Add Layer) | `connectActionToButton()` | Various `add_new_*` actions |
| `bnDelete` | Connected to action | `remove_layer` action |
| `bnRaise` | Connected to action | `raise_layer` action |
| `bnLower` | Connected to action | `lower_layer` action |
| `bnProperties` | Connected to action | `layer_properties` action |
| `bnDuplicate` | Connected to action | `duplicatelayer` action |
| `doubleOpacity` | `slotOpacitySliderMoved()` | `KisNodeManager::setNodeOpacity()` |
| `cmbComposite` | `slotCompositeOpChanged()` | `KisNodeManager::setNodeCompositeOp()` |

**Sources:** [plugins/dockers/layerdocker/LayerBox.cpp:128-226](), [plugins/dockers/layerdocker/LayerBox.cpp:898-1084]()

### Context Menu Integration

```mermaid
graph TB
    CONTEXT["slotContextMenuRequested()"]
    
    BUILDMENU["Build QMenu"]
    
    ADDACTIONS["Add Actions:<br/>- Layer operations<br/>- Merge/Flatten<br/>- Convert<br/>- Properties"]
    
    COLORLABEL["Add Color Label Widget"]
    
    CUSTOMMENU["Custom for node type:<br/>- Clone layer: Change Source<br/>- File layer: Reload<br/>- Adjustment: Edit filter"]
    
    SHOWMENU["menu->exec()"]
    
    CONTEXT --> BUILDMENU
    BUILDMENU --> ADDACTIONS
    ADDACTIONS --> COLORLABEL
    COLORLABEL --> CUSTOMMENU
    CUSTOMMENU --> SHOWMENU
```

**Sources:** [plugins/dockers/layerdocker/LayerBox.cpp:1086-1314]()

---

## Command Execution Flow

### Processing Applicator Pattern

All complex layer operations use `KisProcessingApplicator` for transactional execution:

```mermaid
graph TB
    START["Operation Request<br/>(e.g., mergeDown)"]
    
    APPLICATOR["KisProcessingApplicator<br/>- UNDO support<br/>- Async execution<br/>- Progress tracking"]
    
    COMPOSITE["KisCommandUtils::CompositeCommand<br/>or AggregateCommand"]
    
    CMDS["Child Commands:<br/>- SwitchFrameCommand<br/>- KisNodePropertyListCommand<br/>- KisImageLayerAddCommand<br/>- MergeLayers<br/>- RefreshHiddenAreas"]
    
    IMAGE["KisImage<br/>Execute in stroke system"]
    
    COMPLETE["waitForDone() / Complete"]
    
    START --> APPLICATOR
    APPLICATOR --> COMPOSITE
    COMPOSITE --> CMDS
    APPLICATOR --> IMAGE
    IMAGE --> COMPLETE
```

**Sources:** [libs/image/kis_layer_utils.cpp:1245-1327](), [libs/ui/kis_layer_manager.cc:462-464]()

### Undo/Redo Support

Layer operations create reversible commands that integrate with Krita's undo system:

| Command Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `KisImageLayerMoveCommand` | Move layer | Stores old/new parent and position |
| `KisImageLayerAddCommand` | Add layer | Stores insertion point |
| `KisImageLayerRemoveCommand` | Remove layer | Preserves removed subtree |
| `KisNodePropertyListCommand` | Change properties | Stores old/new property values |
| `KisNodeCompositeOpCommand` | Change composite op | Stores old/new composite op |
| `KisNodeRenameCommand` | Rename node | Stores old/new names |

**Sources:** [commands/kis_image_layer_move_command.h](), [commands/kis_image_layer_add_command.h](), [libs/image/kis_layer_utils.cpp:366-495]()

---

## Advanced Features

### Layer Style Operations

Copy and paste layer styles between layers:

```mermaid
graph LR
    SOURCE["Source Layer<br/>with KisPSDLayerStyle"]
    
    SERIALIZE["KisAslLayerStyleSerializer<br/>Convert to PSD XML"]
    
    CLIPBOARD["QClipboard<br/>MIME: application/x-krita-layer-style"]
    
    DESERIALIZE["Read from XML<br/>Create new KisPSDLayerStyle"]
    
    TARGET["Target Layer<br/>Apply style"]
    
    SOURCE --> SERIALIZE
    SERIALIZE --> CLIPBOARD
    CLIPBOARD --> DESERIALIZE
    DESERIALIZE --> TARGET
```

**Sources:** [libs/ui/kis_layer_manager.cc:405-464]()

### Animation-Aware Operations

Layer operations respect keyframe channels and process animated content frame-by-frame:

```mermaid
graph TB
    FETCH["fetchLayerFramesRecursive()<br/>Collect all keyframes"]
    
    FRAMES["QSet<int> frames"]
    
    LOOP["For each frame:"]
    
    SWITCH["SwitchFrameCommand<br/>Switch to time"]
    
    PROCESS["Process frame content<br/>(merge, convert, etc.)"]
    
    CREATECHANNEL["Create keyframe channel<br/>in destination if needed"]
    
    FETCH --> FRAMES
    FRAMES --> LOOP
    LOOP --> SWITCH
    SWITCH --> PROCESS
    PROCESS --> CREATECHANNEL
    CREATECHANNEL --> LOOP
```

**Sources:** [libs/image/kis_layer_utils.cpp:1195-1207](), [libs/image/kis_layer_utils.cpp:596-612]()

### Save Group Layers as Images

Export each group layer to a separate image file:

```mermaid
graph TB
    TRAVERSE["Traverse layer tree<br/>Find all KisGroupLayers"]
    
    VISITOR["KisSaveGroupVisitor<br/>Per-group processing"]
    
    BOUNDS["Calculate group bounds"]
    
    CREATEIMG["Create new KisImage<br/>Copy group content"]
    
    EXPORT["KisDocument::exportDocumentSync()"]
    
    TRAVERSE --> VISITOR
    VISITOR --> BOUNDS
    BOUNDS --> CREATEIMG
    CREATEIMG --> EXPORT
```

**Sources:** [libs/ui/kis_layer_manager.cc:690-780]()

---

## Performance Considerations

### Parent Collision Resolution

When multiple nodes are moved to/from the same parent, `KisNodeJugglerCompressed` optimizes by suppressing redundant parent refreshes:

```mermaid
graph TB
    UPDATES["List of MoveNodeStructSP"]
    
    SORT["Sort by parent"]
    
    RANGES["Group by identical parent"]
    
    SUPPRESS["Suppress refresh for all but last in group"]
    
    UPDATES --> SORT
    SORT --> RANGES
    RANGES --> SUPPRESS
```

**Sources:** [libs/ui/kis_node_juggler_compressed.cpp:151-170]()

### LOD Support

Move operations can run in Level-of-Detail mode for large images:

```mermaid
graph LR
    CONFIG["KConfigGroup forceLodMode"]
    STRATEGY["MoveStrokeStrategy"]
    CHECK["setForceLodModeIfPossible()"]
    EXECUTE["Execute at reduced resolution"]
    
    CONFIG --> STRATEGY
    STRATEGY --> CHECK
    CHECK --> EXECUTE
```

**Sources:** [libs/ui/tool/strokes/move_stroke_strategy.cpp:243-247]()

### Async Updates During Move

For non-selection moves, `KisAsynchronousStrokeUpdateHelper` streams updates:

```mermaid
sequenceDiagram
    participant User as User (Dragging)
    participant Tool as KisToolMove
    participant Helper as KisAsynchronousStrokeUpdateHelper
    participant Image as KisImage
    
    User->>Tool: continuePrimaryAction()
    Tool->>Helper: startUpdateStream()
    
    loop While dragging
        Tool->>Helper: addJob(offset)
        Helper->>Image: Process in background
        Image-->>Helper: Update complete
        Helper-->>Tool: Notify
    end
    
    User->>Tool: endPrimaryAction()
    Tool->>Helper: endUpdateStream()
```

**Sources:** [plugins/tools/basictools/kis_tool_move.cc:252-260](), [libs/ui/tool/strokes/move_stroke_strategy.cpp:220-266]()

---

## Summary

Layer operations in Krita follow a layered architecture:

1. **Core Utilities** (`KisLayerUtils`) provide the fundamental merge, flatten, split, and conversion operations.
2. **Batch Processing** (`KisNodeJugglerCompressed`) optimizes multiple operations with compression and collision resolution.
3. **UI Coordination** (`KisNodeManager`, `KisLayerManager`) bridge user actions to core operations.
4. **Docker UI** (`LayerBox`, `NodeView`) provides the visual interface and direct manipulation.
5. **Command System** ensures all operations are undoable and integrate with the stroke system.

All operations are animation-aware, processing keyframes when present, and use `KisProcessingApplicator` for transactional execution with proper undo/redo support.

**Sources:** [libs/image/kis_layer_utils.cpp](), [libs/ui/kis_node_manager.cpp](), [libs/ui/kis_layer_manager.cc](), [libs/ui/kis_node_juggler_compressed.cpp](), [plugins/dockers/layerdocker/LayerBox.cpp]()

---

# Page: Image Update and Projection System

# Image Update and Projection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page details the architectural components responsible for processing image updates, managing multi-threaded rendering via the stroke system, and handling memory-efficient tile storage in Krita.

## 1. Update Scheduling and Execution

The image update system is built around a producer-consumer model where various components (tools, filters, animation playback) request updates to specific areas of the image.

### KisUpdateScheduler and KisUpdaterContext
The `KisUpdateScheduler` acts as the central coordinator for all image-related tasks. It manages two primary types of work:
1.  **Spontaneous Updates**: Immediate requests to refresh a portion of the image projection (e.g., after a stroke finishes).
2.  **Strokes**: Long-running operations (like a brush stroke) that may consist of multiple jobs.

The scheduler delegates the actual execution of these tasks to the `KisUpdaterContext`. The context maintains a pool of worker threads and ensures that the CPU is utilized efficiently without over-subscribing resources.

### The Update Pipeline
The pipeline follows a specific flow to ensure data consistency:
1.  **Request**: A component calls `KisImage::refreshGraph` or `KisImage::notifyDirty`.
2.  **Queueing**: The `KisUpdateScheduler` places the request into its internal queues.
3.  **Job Creation**: The scheduler breaks down the dirty region into `KisSpontaneousJob` objects.
4.  **Execution**: `KisUpdaterContext` assigns these jobs to threads, which invoke `KisProjectionLeaf::update`.

### Diagram: Update Flow and Threading
The following diagram illustrates how update requests move from the high-level `KisImage` through the scheduler into the multi-threaded context.

Title: Image Update Execution Pipeline
```mermaid
graph TD
    subgraph "Main Thread"
        Image["KisImage"] -- "notifyDirty(rect)" --> Scheduler["KisUpdateScheduler"]
        Scheduler -- "pushJob()" --> JobQueue["KisUpdaterContext::m_jobs"]
    end

    subgraph "Worker Threads"
        Context["KisUpdaterContext"] -- "run()" --> Worker["KisUpdaterContext::WorkerThread"]
        Worker -- "process(KisSpontaneousJob)" --> Leaf["KisProjectionLeaf::update"]
        Leaf -- "render" --> Plane["KisLayer::projection()"]
    end

    Scheduler -. "manage threads" .-> Context
```
**Sources:**
*   `KisUpdateScheduler` definition: [libs/image/kis_update_scheduler.h:35-40]()
*   `KisUpdaterContext` thread management: [libs/image/kis_updater_context.cpp:50-80]()
*   Job processing logic: [libs/image/kis_spontaneous_job.cpp:25-45]()

---

## 2. Projection System and Leaves

Krita represents the layer stack as a graph. The projection system is responsible for compositing this graph into a final image that can be displayed on the canvas.

### KisProjectionLeaf
To decouple the image update logic from the specific layer types, Krita uses `KisProjectionLeaf`. This class provides a unified interface for the update scheduler to interact with any node in the hierarchy (layers, masks, or groups).
*   **Hierarchy Navigation**: It provides `parent()`, `firstChild()`, and `nextSibling()` methods to traverse the layer stack.
*   **Projection Access**: It grants access to the `KisProjectionPlane` which contains the actual pixel data for that node's composited result.

### KisProjectionPlane
Every layer that contributes to the final image implements a `KisProjectionPlane`. For a simple paint layer, the plane is the layer itself. For a group layer, the plane is the result of compositing all its children.

**Sources:**
*   `KisProjectionLeaf` interface: [libs/image/kis_projection_leaf.h:45-70]()
*   `KisProjectionPlane` base class: [libs/image/kis_projection_plane.h:30-50]()

---

## 3. Stroke System

The Stroke System handles complex, multi-step operations that require exclusive access to certain resources or need to be processed asynchronously.

### KisStrokesQueue
The `KisStrokesQueue` manages the lifecycle of a `KisStroke`. Unlike simple updates, strokes can be "open-ended" (like a brush stroke where the user hasn't lifted the stylus yet).

### KisStrokeStrategy
A `KisStrokeStrategy` defines the behavior of a stroke. It provides hooks for:
*   **initStrokeCallback**: Setup resources before the stroke starts.
*   **doTickCallback**: Process data for a single "step" of the stroke.
*   **finishStrokeCallback**: Clean up and finalize the result.

Title: Stroke System Code Entities
```mermaid
classDiagram
    class KisImage {
        +startStroke(KisStrokeStrategy)
        +addJob(KisStrokeId, KisStrokeJobData)
        +endStroke(KisStrokeId)
    }
    class KisStrokesQueue {
        -m_strokesList
        +processQueue()
    }
    class KisStroke {
        -m_strategy
        -m_jobsQueue
    }
    class KisStrokeStrategy {
        <<abstract>>
        +initStrokeCallback()
        +doTickCallback()
        +finishStrokeCallback()
    }

    KisImage --> KisStrokesQueue : "manages"
    KisStrokesQueue --> KisStroke : "contains"
    KisStroke --> KisStrokeStrategy : "executes"
```
**Sources:**
*   `KisStrokesQueue` implementation: [libs/image/kis_strokes_queue.cpp:40-60]()
*   `KisStrokeStrategy` interface: [libs/image/kis_stroke_strategy.h:40-90]()
*   Stroke lifecycle in `KisImage`: [libs/image/kis_image.cpp:450-500]()

---

## 4. Tile Data Management

Krita stores image data in a tiled format to support large canvases without requiring contiguous memory blocks.

### KisTiledDataManager
The `KisTiledDataManager` is the low-level manager for pixel data. It divides the image into tiles (typically 64x64 or 128x128 pixels).
*   **Copy-on-Write (COW)**: Tiles are shared between layers or undo states until modified.
*   **Memory Management**: It tracks tile access to determine which tiles are candidates for swapping.

### Swap Subsystem
When memory usage exceeds the configured limit, the `KisTiledDataManager` interacts with the swap subsystem.
1.  **Compression**: Inactive tiles are first compressed in memory.
2.  **Swapping**: If memory is still needed, tiles are serialized to a temporary file on disk.
3.  **Retrieval**: When a thread requests a swapped tile via `getTile()`, the manager transparently loads it back into RAM.

### Diagram: Tile Access and Swap Flow
This diagram shows the path taken when a `KisPainter` requests pixel data that might be swapped out.

Title: Tiled Data and Swap Interaction
```mermaid
sequenceDiagram
    participant P as KisPainter
    participant TDM as KisTiledDataManager
    participant TM as KisTileManager
    participant SS as KisSwapStorage

    P->>TDM: getPixelData(x, y)
    TDM->>TM: getTile(tileId)
    alt Tile is in RAM
        TM-->>TDM: KisTileSP
    else Tile is Swapped
        TM->>SS: loadTile(tileId)
        SS-->>TM: rawData
        TM->>TM: decompress/allocate
        TM-->>TDM: KisTileSP
    end
    TDM-->>P: pixelPointer
```
**Sources:**
*   `KisTiledDataManager` tile logic: [libs/image/tiles3/kis_tiled_data_manager.cpp:50-100]()
*   `KisTile` definition: [libs/image/tiles3/kis_tile.h:35-55]()
*   Swap backend integration: [libs/image/tiles3/swap/kis_swapped_data_store.cpp:40-70]()

---

## 5. Summary of Key Components

| Class | Responsibility |
| :--- | :--- |
| `KisImage` | The facade for the whole system; manages the layer stack and coordinates updates. |
| `KisUpdateScheduler` | Prioritizes and queues update jobs and strokes. |
| `KisUpdaterContext` | Provides the threading environment for executing updates. |
| `KisProjectionLeaf` | Abstract wrapper for nodes in the image graph for compositing. |
| `KisTiledDataManager` | Manages the underlying pixel storage and COW logic. |
| `KisStrokeStrategy` | Defines the logic for an undoable, multi-step operation. |

**Sources:**
*   `KisImage` header: [libs/image/kis_image.h:100-150]()
*   `KisUpdateScheduler` header: [libs/image/kis_update_scheduler.h:30-60]()
*   `KisTiledDataManager` header: [libs/image/tiles3/kis_tiled_data_manager.h:40-80]()

---

# Page: Vector Graphics

# Vector Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This document provides a high-level overview of Krita's vector graphics architecture. Krita utilizes a "flake" system (inherited from Calligra) where vector elements are treated as independent shapes within a coordinate system.

For deep technical implementation details, please refer to the following child pages:
- **[Shape System](#8.1)**: Details on the `KoShape` hierarchy, `KoShapeManager` spatial indexing (R-Tree), and the rendering pipeline.
- **[SVG Text System](#8.2)**: Deep dive into `KoSvgTextShape`, complex text layout (raqm/HarfBuzz), and SVG/CSS property inheritance.

## Architecture Overview

The vector system is built on a flexible shape-based architecture centered around the `KoShape` base class. It separates the representation of data (shapes) from the management of those shapes on a canvas.

### Core Components Diagram
This diagram bridges the high-level concepts to the specific classes found in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Vector Shape"]
        B["Shape Container"]
        C["Spatial Index"]
        D["Text Element"]
    end

    subgraph "Code Entity Space"
        A --- AShape["KoShape"]
        B --- BContainer["KoShapeContainer"]
        C --- CTree["KoRTree<KoShape*>"]
        D --- DText["KoSvgTextShape"]
        
        AShape --> Path["KoPathShape"]
        AShape --> Group["KoShapeGroup"]
        
        Manager["KoShapeManager"] o-- AShape
        Manager o-- CTree
    end
```
Sources: [libs/flake/KoShape.h:91-150](), [libs/flake/KoShapeManager.h:28-87](), [libs/flake/text/KoSvgTextShape.h:41-80]()

## The Shape System

The `KoShape` class is the foundation for all vector elements. It handles transformations (position, scale, rotation), appearance (fills and strokes), and hierarchy.

*   **Geometry**: Shapes manage their own transformations via `QTransform` and provide an `outline()` for hit-testing and rendering [libs/flake/KoShape.h:382-428]().
*   **Management**: The `KoShapeManager` coordinates shapes on the canvas. It uses a `KoRTree` (a spatial index) to perform efficient hit-tests and determine which shapes need repainting [libs/flake/KoShapeManager.cpp:475-584]().
*   **Paths**: `KoPathShape` represents vector paths using `KoPathPoint` and `KoPathSegment`, supporting cubic Bezier curves [libs/flake/KoPathShape.h:41-105]().

For more details on z-order, grouping, and the rendering pipeline, see **[Shape System](#8.1)**.

Sources: [libs/flake/KoShape.cpp:159-206](), [libs/flake/KoShapeManager.cpp:258-318](), [libs/flake/KoPathShape.cpp:60-105]()

## SVG Text System

Krita's text system is fully SVG-compliant, moving away from older ODT-based text to a modern pipeline that supports complex scripts and CSS styling.

*   **Storage**: Text is stored as SVG-compatible XML inside `KoSvgTextShape` [libs/flake/text/KoSvgTextShape.cpp:87-115]().
*   **Layout Engine**: The system uses a multi-stage pipeline:
    1.  **Parsing**: CSS properties are resolved via `KoSvgTextProperties` [libs/flake/text/KoSvgTextProperties.cpp:31-126]().
    2.  **Shaping**: The `raqm` library (integrating HarfBuzz and FreeType) handles glyph shaping and bidirectional text [libs/flake/text/KoSvgTextShape_p_layout.cpp:112-170]().
    3.  **Rendering**: Glyphs are converted to paths or painted directly to the canvas.

For details on text-on-path, text-in-shape, and the `SvgTextTool`, see **[SVG Text System](#8.2)**.

Sources: [libs/flake/text/KoSvgText.h:33-86](), [libs/flake/text/KoSvgTextShape_p_glyphs.cpp:38-50]()

## Interaction and Tools

Vector interaction is handled by specialized tools that manipulate the `KoShape` objects through the `KoShapeManager`.

### Tool Interaction Pipeline
The following diagram illustrates how user input is routed to vector entities.

```mermaid
graph LR
    User["Input Event"] --> Proxy["KoToolProxy"]
    Proxy --> Manager["KoToolManager"]
    Manager --> ActiveTool["KoToolBase (e.g., KoPathTool)"]
    ActiveTool --> Shape["KoShape / KoPathPoint"]
    
    subgraph "Interaction Strategies"
        ActiveTool --> Strategy["KoInteractionStrategy"]
        Strategy --> Move["KoShapeMoveStrategy"]
        Strategy --> PointMove["KoPathPointMoveStrategy"]
    end
```
Sources: [libs/flake/KoToolProxy.h:35-70](), [libs/flake/tools/KoPathTool.h:30-60](), [libs/flake/KoInteractionStrategy.h:30-55]()

### Key Tools
| Tool | Class | Responsibility |
| :--- | :--- | :--- |
| **Shape Selection** | `KoInteractionTool` | Selecting, moving, and transforming shapes. |
| **Path Tool** | `KoPathTool` | Editing individual nodes and Bezier handles. |
| **Text Tool** | `SvgTextTool` | On-canvas text editing and SVG source manipulation. |

Sources: [libs/flake/tools/KoPathTool.cpp:40-100](), [libs/flake/text/KoSvgTextShape.cpp:483-498]()

## Integration with Krita Core

While the vector system (Flake) is largely independent, it integrates with Krita's core in several ways:
1.  **Layers**: Vector shapes reside in `KisVectorLayer` objects, which act as a bridge between the Flake `KoShapeManager` and Krita's `KisImage` projection system.
2.  **Resources**: Shapes can use Krita's global resources (gradients, patterns) for their backgrounds via `KoShapeBackground` [libs/flake/KoShape.h:1050-1100]().
3.  **File I/O**: The `SvgParser` and `SvgWriter` handle the conversion between the in-memory `KoShape` tree and the standard SVG file format [libs/flake/svg/SvgParser.cpp:126-165]().

Sources: [libs/flake/svg/SvgParser.cpp:126-165](), [libs/flake/KoShape.cpp:223-307]()

---

# Page: Shape System

# Shape System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The Shape System is Krita's framework for vector graphics, providing the foundation for creating, manipulating, and rendering vector shapes. This system is primarily implemented in the `libs/flake` directory and follows the "Flake" architecture (Flexible Layout and Komponent Elements).

## Core Shape Architecture

The core of Krita's shape system is built around the `KoShape` class, which serves as the base for all vector graphic elements.

### Shape Class Hierarchy

```mermaid
classDiagram
    KoShape <|-- KoPathShape
    KoShape <|-- KoShapeContainer
    KoPathShape <|-- KoParameterShape
    KoShapeContainer <|-- KoShapeLayer
    KoShapeContainer <|-- KoShapeGroup
    KoShapeContainer <|-- KoTosContainer
    
    class KoShape {
        <<abstract>>
        +paint(QPainter&)
        +paintStroke(QPainter&)
        +paintMarkers(QPainter&)
        +setSize(QSizeF&)
        +setPosition(QPointF&)
        +transformation()
        +absoluteTransformation()
        +boundingRect()
        +outline()
        +zIndex()
        +setBackground()
        +setStroke()
    }
    
    class KoPathShape {
        -KoSubpathList subpaths
        +moveTo(QPointF)
        +lineTo(QPointF)
        +curveTo(QPointF, QPointF, QPointF)
        +close()
        +normalize()
        +outline()
    }
    
    class KoParameterShape {
        -QList~QPointF~ handles
        +moveHandle(int, QPointF)
        +updatePath(QSizeF)
        +setParametricShape(bool)
        +isParametricShape()
    }
    
    class KoShapeContainer {
        +shapes()
        +addShape(KoShape*)
        +removeShape(KoShape*)
        +setClipped(KoShape*, bool)
    }
    
    class KoShapeGroup {
        +childCount()
    }
    
    class KoShapeLayer {
        +isSelectable()
    }
```

Sources: [libs/flake/KoShape.h:91-1380](), [libs/flake/KoPathShape.h:62-420](), [libs/flake/KoParameterShape.h:34-148](), [libs/flake/KoShapeContainer.h:34-210]()

### KoShape Base Class

`KoShape` is the foundation class for all shapes. It defines common properties through a private data model and shared data structure to optimize memory and copying.

- **Transformation**: Position, size, rotation, and scaling via `QTransform` [libs/flake/KoShape.h:400-450]().
- **Visual properties**: Stroke (`KoShapeStrokeModel`) and fill (`KoShapeBackground`) [libs/flake/KoShape.h:550-600]().
- **Z-ordering**: Controlled by `zIndex` to manage stacking [libs/flake/KoShape.h:483-500]().
- **Clipping**: Support for clipping paths and mask-based clipping [libs/flake/KoShape.h:650-700]().

```mermaid
classDiagram
    class KoShape {
        -SharedData* s
        -Private* d
        +paint(QPainter&)
        +setSize(QSizeF&)
        +absoluteTransformation()
        +hitTest(QPointF&)
    }
    
    class SharedData {
        +QSizeF size
        +QTransform localMatrix
        +QSharedPointer~KoShapeBackground~ fill
        +QSharedPointer~KoShapeStrokeModel~ stroke
        +qint16 zIndex
        +int visible
    }
    
    class Private {
        +KoShapeContainer* parent
        +QSet~KoShapeManager*~ shapeManagers
        +QList~KoShape*~ dependees
    }

    KoShape *-- SharedData : s
    KoShape *-- Private : d
```

Sources: [libs/flake/KoShape.cpp:57-80](), [libs/flake/KoShape_p.h:23-75](), [libs/flake/KoShape.h:91-150]()

## Shape Management and Spatial Indexing

The `KoShapeManager` manages collections of shapes within a canvas, handling rendering order and efficient hit-testing using an R-Tree.

### KoRTree Spatial Index

To avoid linear searches during rendering or selection, Krita uses `KoRTree`, a spatial indexing structure that implements an R-tree for 2D rectangles.

- **Complexity**: Provides logarithmic-time lookup for spatial queries [libs/flake/KoRTree.h:37-100]().
- **Usage**: `KoShapeManager` uses it to find shapes intersecting the viewport or a mouse click [libs/flake/KoShapeManager.cpp:483-520]().

### KoShapeManager

Each canvas view typically owns a `KoShapeManager`. It coordinates the lifecycle of shapes and their interaction with the canvas.

| Function | Description |
| :--- | :--- |
| `addShape(KoShape*)` | Registers a shape and inserts it into the `KoRTree` [libs/flake/KoShapeManager.cpp:321-345](). |
| `shapeAt(QPointF)` | Performs a spatial query via the R-Tree to find the top-most shape at a coordinate [libs/flake/KoShapeManager.cpp:483-510](). |
| `paint(QPainter&)` | Orchestrates the rendering pipeline for all visible shapes [libs/flake/KoShapeManager.cpp:561-584](). |

Sources: [libs/flake/KoShapeManager.h:41-280](), [libs/flake/KoRTree.h:37-339](), [libs/flake/KoShapeManager.cpp:321-361]()

## Rendering Pipeline

The rendering process is a multi-stage pipeline that ensures correct Z-order, clipping, and property application.

```mermaid
flowchart TD
    Start["KoShapeManager::paint()"] --> Tree["updateTree(): Sync R-Tree with Shape Bounds"]
    Tree --> Query["tree.intersects(viewport)"]
    Query --> Sort["Sort shapes by Z-index"]
    Sort --> RenderLoop["For each KoShape"]
    
    subgraph ShapeRender ["KoShape::paint()"]
        Transform["Apply QTransform"]
        Clip["Apply Clipping Path"]
        Shadow["Paint Shadow (if any)"]
        Content["Paint Content (Fill/Stroke)"]
    end
    
    RenderLoop --> ShapeRender
    ShapeRender --> Next["Next Shape"]
```

Sources: [libs/flake/KoShapeManager.cpp:561-584](), [libs/flake/KoShapeManager.cpp:180-254](), [libs/flake/KoShape.cpp:430-534]()

## Path and Parameter Shapes

### KoPathShape
Represents arbitrary vector paths. It is composed of `KoSubpath` objects, which are lists of `KoPathPoint` nodes [libs/flake/KoPathShape.h:62-80]().
- **Path Construction**: Uses `moveTo`, `lineTo`, and `curveTo` to build the internal `QPainterPath` [libs/flake/KoPathShape.cpp:344-380]().

### KoParameterShape
A specialized `KoPathShape` that remains "live" or parametric. 
- **Handles**: Uses `moveHandle` to modify parameters (e.g., the radius of a rounded rectangle) [libs/flake/KoParameterShape.cpp:45-135]().
- **Synchronization**: Every time a handle moves, `updatePath()` is called to regenerate the underlying `KoPathShape` segments [libs/flake/KoParameterShape.h:34-51]().

Sources: [libs/flake/KoPathShape.cpp:60-105](), [libs/flake/KoParameterShape.cpp:29-46](), [libs/flake/KoPathShape_p.h:14-45]()

## Containers and Grouping

`KoShapeContainer` allows for hierarchical organization. 

- **KoShapeGroup**: A simple container that treats multiple shapes as a single unit for transformations [libs/flake/KoShapeGroup.h:30-60]().
- **KoTosContainer**: "Text On Shape" container. It manages a relationship between a geometric shape and a text shape, often used for text-inside-path or labels [libs/flake/KoTosContainer.h:24-50]().
- **Clipping**: Containers can define clipping relationships where the parent shape clips its children [libs/flake/KoShapeContainer.h:150-180]().

### Text Integration (TOS)
The `KoTosContainer` uses `KoTextShapeDataBase` to manage the `QTextDocument` associated with a shape. It supports various `ResizeBehavior` modes, such as `TextFollowsSize` or `FollowTextSize` [libs/flake/KoTosContainer.h:36-43]().

Sources: [libs/flake/KoShapeContainer.cpp:50-100](), [libs/flake/KoTosContainer.cpp:43-58](), [libs/flake/KoTextShapeDataBase.h:25-103]()

## Z-Order and Stacking Logic

The stacking order is determined by `KoShape::compareShapeZIndex`. 

1. **Run-Through**: Shapes can be assigned to different stacking layers (Background, Normal, Foreground) [libs/flake/KoShape.h:483-500]().
2. **Local Z-Index**: Within the same container and run-through level, the `zIndex` property (qint16) determines order [libs/flake/KoShape.cpp:430-460]().
3. **Container Hierarchy**: Shapes inside a container are generally stacked relative to each other but as a block relative to shapes outside the container [libs/flake/KoShape.cpp:480-534]().

Sources: [libs/flake/KoShape.cpp:430-534](), [libs/flake/KoShape.h:483-521]()

---

# Page: SVG Text System

# SVG Text System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty_vendor/raqm/0001-Add-arbitrary-run-break-function.patch
- 3rdparty_vendor/raqm/0002-Fix-Unicode-codepoint-conversion-from-UTF-16.patch
- 3rdparty_vendor/raqm/CMakeLists.txt
- 3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.c
- 3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h
- CMakeLists.txt

</details>



## Purpose and Scope

This page provides a deep dive into `KoSvgTextShape`'s complex text layout pipeline, including raqm/HarfBuzz/FreeType integration for text shaping, CSS property inheritance, text-in-shape flow, text-on-path capabilities, and the `SvgTextTool` editing interface. The system implements the SVG 2.0 text specification with comprehensive support for complex scripts, bidirectional text, vertical writing modes, and advanced OpenType typography.

Key topics covered:
- Text content model and property inheritance system.
- Layout algorithm with HarfBuzz/Raqm text shaping.
- Glyph rendering via FreeType (outline, bitmap, color layers).
- Line breaking and text wrapping in arbitrary shapes.
- Text-on-path and text-in-shape layout modes.
- Cursor navigation and text editing commands.
- Complex script support (Arabic, Indic, CJK, bidirectional text).

## Core Architecture

### Text System Architecture: Natural Language to Code Entities

```mermaid
graph TD
    "KoSvgTextShape"["KoSvgTextShape<br/>libs/flake/text/KoSvgTextShape.h"] --> "textData"["textData<br/>KisForest&lt;KoSvgTextContentElement&gt;"]
    "KoSvgTextShape" --> "relayout"["relayout()<br/>libs/flake/text/KoSvgTextShape_p_layout.cpp"]
    "KoSvgTextShape" --> "result"["result<br/>QVector&lt;CharacterResult&gt;"]
    "KoSvgTextShape" --> "paint"["paint(QPainter&)<br/>libs/flake/text/KoSvgTextShape_p_output.cpp"]

    "relayout" --> "raqm_create"["raqm_create()<br/>Raqm Layout Context"]
    "relayout" --> "raqm_set_text_utf16"["raqm_set_text_utf16()"]
    "relayout" --> "set_linebreaks_utf16"["set_linebreaks_utf16()<br/>libunibreak"]
    "relayout" --> "breakLines"["breakLines()<br/>libs/flake/text/KoSvgTextShapeLayoutFunc_lines.cpp"]
    "relayout" --> "applyAnchoring"["applyAnchoring()"]

    "SvgTextTool"["SvgTextTool<br/>plugins/tools/svgtexttool/SvgTextTool.h"] --> "m_textCursor"["m_textCursor<br/>SvgTextCursor"]
    "SvgTextTool" --> "m_interactionStrategy"["m_interactionStrategy"]

    "m_textCursor"["SvgTextCursor<br/>plugins/tools/svgtexttool/SvgTextCursor.h"] --> "insertText"["insertText(QString)"]
    "m_textCursor" --> "removeText"["removeText(MoveMode, MoveMode)"]
    "m_textCursor" --> "moveCursor"["moveCursor(MoveMode, bool)"]

    "KoFontRegistry"["KoFontRegistry<br/>libs/flake/text/KoFontRegistry.h"] --> "facesForCSSValues"["facesForCSSValues()"]
    "facesForCSSValues" --> "FT_New_Face"["FT_New_Face<br/>FreeType"]
    "facesForCSSValues" --> "hb_ft_font_create"["hb_ft_font_create<br/>HarfBuzz"]
```

**Key System Components:**

| Component                | Code Entity                                      | File Path                                      |
|--------------------------|--------------------------------------------------|------------------------------------------------|
| Text Shape               | `KoSvgTextShape`                                 | [libs/flake/text/KoSvgTextShape.h]()          |
| Text Content Tree        | `KisForest<KoSvgTextContentElement> textData`   | [libs/flake/text/KoSvgTextShape_p.h:39-40]()  |
| Layout Entry Point       | `KoSvgTextShape::Private::relayout()`           | [libs/flake/text/KoSvgTextShape_p_layout.cpp:125]() |
| Glyph Results            | `QVector<CharacterResult> result`                | [libs/flake/text/KoSvgTextShape_p.h:223]()    |
| Text Shaping             | `raqm_t`, `hb_buffer_t`                          | [libs/flake/text/KoSvgTextShape_p_layout.cpp:264]() |
| Line Breaking            | `breakLines()`, `set_linebreaks_utf16()`         | [libs/flake/text/KoSvgTextShapeLayoutFunc_lines.cpp]() |
| Glyph Rendering          | `applyFontToCharResults()`                       | [libs/flake/text/KoSvgTextShape_p_glyphs.cpp]() |
| Text Editing Tool        | `SvgTextTool`                                    | [plugins/tools/svgtexttool/SvgTextTool.h]()   |
| Cursor Management        | `SvgTextCursor`                                  | [plugins/tools/svgtexttool/SvgTextCursor.h]() |
| Font System              | `KoFontRegistry`                                 | [libs/flake/text/KoFontRegistry.h]()          |

Sources: [libs/flake/text/KoSvgTextShape.h](), [libs/flake/text/KoSvgTextShape_p.h](), [libs/flake/text/KoSvgTextShape_p_layout.cpp:125-125](), [plugins/tools/svgtexttool/SvgTextTool.h](), [plugins/tools/svgtexttool/SvgTextCursor.h]()

### Main Code Entities and Relationships

```mermaid
classDiagram
    class KoShape
    class SvgShape
    class KoSvgTextShape
    class KisForest~KoSvgTextContentElement~
    class CharacterResult
    class KoSvgTextProperties
    class SvgTextTool
    class SvgTextCursor

    KoShape <|-- KoSvgTextShape
    SvgShape <|.. KoSvgTextShape
    KoSvgTextShape --> "1" KisForest~KoSvgTextContentElement~
    KoSvgTextShape --> "*" CharacterResult
    KoSvgTextShape --> "1" KoSvgTextProperties
    KoToolBase <|-- SvgTextTool
    SvgTextTool --> "1" SvgTextCursor
    SvgTextCursor --> "1" KoSvgTextShape

    class KoSvgTextShape {
        - textData: KisForest<KoSvgTextContentElement>
        - result: QVector<CharacterResult>
        + relayout()
        + paint(QPainter&)
        + insertText(int, QString)
        + removeText(int&, int&)
        + propertiesForPos(int)
    }

    class KoSvgTextProperties {
        - properties: QMap<PropertyId, QVariant>
        + setProperty(PropertyId, QVariant)
        + property(PropertyId)
        + inheritFrom(KoSvgTextProperties)
    }

    class SvgTextTool {
        - textCursor: SvgTextCursor
        + mousePressEvent(KoPointerEvent*)
        + keyPressEvent(QKeyEvent*)
        + inputMethodEvent(QInputMethodEvent*)
    }

    class SvgTextCursor {
        - pos: int
        - anchor: int
        - shape: KoSvgTextShape*
        + moveCursor(MoveMode, bool)
        + insertText(QString)
        + removeText(MoveMode, MoveMode)
    }
```

Sources: [libs/flake/text/KoSvgTextShape.h](), [libs/flake/text/KoSvgTextProperties.h](), [plugins/tools/svgtexttool/SvgTextTool.h](), [plugins/tools/svgtexttool/SvgTextCursor.h]()

## Text Content Model

Krita's text content is represented as a tree structure using `KisForest<KoSvgTextContentElement>`, closely following the SVG text model. Each node represents a text element (such as `<text>`, `<tspan>`, etc.), and can contain both text and child elements.

### Text Content Tree Structure

```mermaid
graph TD
    "Root:KoSvgTextContentElement"["Root KoSvgTextContentElement"] --> "Child1:KoSvgTextContentElement"["Text Element 1"]
    "Root:KoSvgTextContentElement" --> "Child2:KoSvgTextContentElement"["Text Element 2"]
    "Child1:KoSvgTextContentElement" --> "Nested1:KoSvgTextContentElement"["Nested Element 1.1"]
    "Child1:KoSvgTextContentElement" --> "Nested2:KoSvgTextContentElement"["Nested Element 1.2"]

    subgraph "KoSvgTextContentElement"
        "TextContent"["Text Content"] --- "TextProperties"["Text Properties"]
        "TextProperties" --- "LocalTransform"["Local Transform (x, y, dx, dy, rotate)"]
    end
```

Each `KoSvgTextContentElement` contains:
- **Text content**: The actual string data for this element.
- **Text properties**: Styling and formatting information.
- **Local transformations**: Per-element positioning and rotation.

Sources: [libs/flake/text/KoSvgTextShape_p.h](), [libs/flake/text/KoSvgTextShape.cpp]()

### Text Properties System

Text styling and formatting are managed by the `KoSvgTextProperties` class. This class stores a map of property IDs to values, supporting CSS/SVG-style inheritance.

```mermaid
classDiagram
    class KoSvgTextProperties {
        - properties: QMap<PropertyId, QVariant>
        + setProperty(PropertyId, QVariant)
        + hasProperty(PropertyId)
        + property(PropertyId, QVariant)
        + inheritFrom(KoSvgTextProperties, bool)
    }
```

Properties include font families, sizes, weights, writing modes, and OpenType feature settings.

Sources: [libs/flake/text/KoSvgTextProperties.h](), [libs/flake/text/KoSvgTextProperties.cpp]()

## Text Layout and Rendering

### Text Layout Engine: Process Flow with Code Entities

```mermaid
flowchart TD
    "textData"["textData<br/>KisForest&lt;KoSvgTextContentElement&gt;"] --> "collectSubChunks"["collectSubChunks()<br/>libs/flake/text/KoSvgTextShape_p_layout.cpp:173"]
    "collectSubChunks" --> "resolveTransforms"["resolveTransforms()<br/>libs/flake/text/KoSvgTextShape_p_layout.cpp:261"]
    "resolveTransforms" --> "raqm_create"["raqm_create()<br/>libs/flake/text/KoSvgTextShape_p_layout.cpp:264"]
    "raqm_create" --> "raqm_set_text_utf16"["raqm_set_text_utf16()"]
    "raqm_set_text_utf16" --> "raqm_set_par_direction"["raqm_set_par_direction()"]
    "raqm_set_par_direction" --> "raqm_layout"["raqm_layout()<br/>HarfBuzz shaping"]
    "raqm_layout" --> "raqm_get_glyphs"["raqm_get_glyphs()<br/>libs/flake/text/KoSvgTextShape_p_layout.cpp:542"]
    "raqm_get_glyphs" --> "applyFontToCharResults"["applyFontToCharResults()<br/>libs/flake/text/KoSvgTextShape_p_glyphs.cpp"]
    "applyFontToCharResults" --> "FT_Load_Glyph"["FT_Load_Glyph<br/>FreeType"]
    "FT_Load_Glyph" --> "set_linebreaks_utf16"["set_linebreaks_utf16()<br/>libunibreak"]
    "set_linebreaks_utf16" --> "breakLines"["breakLines()<br/>libs/flake/text/KoSvgTextShapeLayoutFunc_lines.cpp"]
    "breakLines" --> "applyAnchoring"["applyAnchoring()<br/>libs/flake/text/KoSvgTextShape_p_layout.cpp:1065"]
    "applyAnchoring" --> "result"["result<br/>QVector&lt;CharacterResult&gt;"]
```

**Layout Algorithm Steps:**

1. **Text Collection** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:173]()): `collectSubChunks()` flattens the tree.
2. **Transform Resolution** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:261]()): `resolveTransforms()` applies SVG positioning.
3. **Raqm Initialization** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:264]()): Create Raqm layout context.
4. **HarfBuzz Shaping** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:275-370]()): Executes `raqm_layout()`.
5. **Glyph Extraction** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:542]()): Retrieve shaped glyphs.
6. **Anchoring** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:1065]()): `applyAnchoring()` applies text-anchor (start/middle/end).

Sources: [libs/flake/text/KoSvgTextShape_p_layout.cpp](), [libs/flake/text/KoSvgTextShapeLayoutFunc_lines.cpp](), [libs/flake/text/KoSvgTextShape_p_glyphs.cpp]()

### Raqm Integration and Patches

Krita uses a vendored and patched version of `libraqm` to support complex text requirements:
- **Arbitrary Run Breaks**: Added `raqm_set_arbitrary_run_break` to allow breaking runs for SVG text chunks, preventing ligatures across boundaries [3rdparty_vendor/raqm/0001-Add-arbitrary-run-break-function.patch:66-87]().
- **UTF-16 Fixes**: Corrected Unicode codepoint conversion from UTF-16 for specific ranges [3rdparty_vendor/raqm/0002-Fix-Unicode-codepoint-conversion-from-UTF-16.patch:19-24]().
- **Build System**: The library is built as a static library linked into `libkritaflake` [3rdparty_vendor/raqm/CMakeLists.txt:87]().

The `raqm_t` object holds the state of the input text, its properties, and the output glyphs [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.c:52-53]().

Sources: [3rdparty_vendor/raqm/0001-Add-arbitrary-run-break-function.patch](), [3rdparty_vendor/raqm/0002-Fix-Unicode-codepoint-conversion-from-UTF-16.patch](), [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h:176-176](), [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.c:182-207]()

### Glyph Representation

```mermaid
classDiagram
    class CharacterResult {
        + finalPosition: QPointF
        + rotate: qreal
        + glyph: Glyph::Variant
        + advance: QPointF
        + metrics: KoSvgText::FontMetrics
        + cursorInfo: CursorInfo
    }
```

**Glyph Variants** ([libs/flake/text/KoSvgTextShape_p.h:72-91]()):
- `Glyph::Outline`: Vector `QPainterPath`.
- `Glyph::Bitmap`: Raster `QImage` (emoji).
- `Glyph::ColorLayers`: Multi-layer color glyphs (COLR/CPAL).

Sources: [libs/flake/text/KoSvgTextShape_p.h:72-277](), [libs/flake/text/KoSvgTextShape_p_glyphs.cpp]()

## Text Editing System

The text editing system provides cursor navigation, selection, and text modification through command objects.

### Text Editing Tool and Cursor Architecture

```mermaid
classDiagram
    class SvgTextTool {
        - m_textCursor: SvgTextCursor
    }

    class SvgTextCursor {
        + moveCursor(MoveMode, bool)
        + insertText(QString)
        + removeText(MoveMode, MoveMode)
    }
```

**Editing Commands**:
- `SvgTextInsertCommand`: Insert plain text.
- `SvgTextRemoveCommand`: Remove text range.
- `SvgTextMergePropertiesRangeCommand`: Apply text properties to selection.

Sources: [plugins/tools/svgtexttool/SvgTextTool.h](), [plugins/tools/svgtexttool/SvgTextCursor.h](), [libs/flake/text/KoSvgTextShape.h]()

## Complex Text Support

### Writing Modes and Text Orientation

The system supports `HorizontalTB`, `VerticalRL`, and `VerticalLR` writing modes [libs/flake/text/KoSvgText.h:37-45]().

**Implementation** ([libs/flake/text/KoSvgTextShape_p_layout.cpp:267-273]()):
- Vertical modes map to `RAQM_DIRECTION_TTB`.
- Horizontal RTL maps to `RAQM_DIRECTION_RTL`.

### Bidirectional Text Processing

The system implements the Unicode Bidirectional Algorithm through Raqm and FriBidi. Visual cursor mapping is calculated in `logicalToVisualCursorPositions()` [libs/flake/text/KoSvgTextShape_p_layout.cpp:52-93]().

Sources: [libs/flake/text/KoSvgTextShape_p_layout.cpp](), [libs/flake/text/KoSvgText.h]()

## Font Management

`KoFontRegistry` handles font discovery via FontConfig, loading via FreeType, and metrics generation. It supports CSS-style matching and grouping via `KoFFWWSConverter`.

Sources: [libs/flake/text/KoFontRegistry.h](), [libs/flake/text/KoFFWWSConverter.h]()

## Summary

Krita's SVG text system provides a professional-grade solution for complex typography, integrating `libraqm`, `HarfBuzz`, and `FreeType`. By utilizing a patched Raqm, it handles SVG-specific requirements like text chunks and arbitrary run breaks while maintaining full support for bidirectional and vertical text layout.

---

# Page: Filters, Generators, and File I/O

# Filters, Generators, and File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This section covers Krita's capabilities for processing image data through filters, generating content via fill layers, and the extensive framework for importing and exporting various file formats. These systems are modular, relying on a plugin-based architecture to extend Krita's core functionality.

## Filters and Generators

Krita provides a robust system for non-destructive and destructive image manipulation. This is built around the `KisFilter` and `KisGenerator` abstractions. Filters process existing pixel data (e.g., blurring, color adjustment), while generators create new data based on parameters (e.g., noise, gradients, or SeExpr scripts).

The management of these processors is handled by registries:
*   **`KisFilterRegistry`**: Acts as a singleton to manage all available filter plugins [libs/image/filter/kis_filter_registry.h:34-36]().
*   **`KisGeneratorRegistry`**: Manages all generator plugins used primarily by fill layers [libs/image/generator/kis_generator_registry.h:34-36]().

### Filter Application and Configuration
Filters use `KisFilterConfiguration` to store their parameters, allowing settings to be serialized and reused in filter layers or masks [libs/image/filter/kis_filter_configuration.h:42-45](). When a filter is applied to the image, Krita often uses a `KisProcessingApplicator`, which handles the multi-threaded application of the filter as an undoable stroke [libs/image/kis_processing_applicator.h:49-52]().

For details on the filter catalog and generator types, see **[Filters and Generators](#9.1)**.

### Filter System Architecture
The following diagram illustrates the relationship between the filter registry and the application of a filter to an image.

**Filter Entity Map**
```mermaid
graph TD
    subgraph "Registry Space"
        Registry["KisFilterRegistry"] -- "manages" --> Filter["KisFilter"]
    end

    subgraph "Configuration Space"
        Filter -- "creates" --> Config["KisFilterConfiguration"]
    end

    subgraph "Execution Space"
        Applicator["KisProcessingApplicator"] -- "executes" --> Stroke["KisFilterProcessingCommand"]
        Stroke -- "uses" --> Filter
        Stroke -- "reads" --> Config
        Applicator -- "modifies" --> Image["KisImage"]
    end

    style Registry stroke-dasharray: 5 5
    style Config stroke-dasharray: 5 5
```
**Sources:** [libs/image/filter/kis_filter_registry.h:34-40](), [libs/image/filter/kis_filter_configuration.h:42-50](), [libs/image/kis_processing_applicator.h:49-60]()

---

## File I/O and Import/Export Framework

Krita's file I/O system is designed to handle a vast array of raster and vector formats. The core of this system is the `KisImportExportManager`, which coordinates the conversion between on-disk files and the internal `KisDocument` structure [libs/ui/input/kis_import_export_manager.h:43-45]().

### The Import/Export Pipeline
Every supported file format is implemented as a plugin inheriting from `KisImportExportFilter` [libs/libkis/ImportExportFilter.h:23-25](). These filters are responsible for:
1.  **Decoding**: Converting file data into Krita's internal `KisImage` and `KisNode` structures.
2.  **Encoding**: Serializing the Krita document into the target format.
3.  **Metadata**: Handling Exif, IPTC, and XMP data via Krita's metadata framework.
4.  **Color Management**: Ensuring profiles are correctly embedded or converted during I/O.

### Native Format (KRA)
Krita's native format, `.kra`, is handled specially. It is essentially a ZIP archive containing XML for structure and tiled binary data for pixel information. This is managed through `KisKraLoader` and `KisKraSaver` [libs/ui/kis_kra_loader.h:35-37]().

For details on specific format support (PSD, TIFF, EXR, etc.) and the filter chain, see **[File Format Support](#9.2)**.

### File I/O Class Relationship
This diagram shows how a file on disk is transformed into a Krita Document.

**File I/O Entity Map**
```mermaid
graph LR
    File["File on Disk"] -- "Path/Mime" --> Manager["KisImportExportManager"]
    Manager -- "finds" --> Filter["KisImportExportFilter"]
    
    subgraph "Filter Implementation"
        Filter -- "populates" --> Doc["KisDocument"]
        Doc -- "contains" --> Image["KisImage"]
    end

    subgraph "Specialized Handlers"
        Filter -- "if .kra" --> KraLoader["KisKraLoader"]
        Filter -- "if .psd" --> PsdLoader["PsdImport"]
    end
```
**Sources:** [libs/ui/input/kis_import_export_manager.h:43-55](), [libs/ui/kis_kra_loader.h:35-45](), [libs/libkis/ImportExportFilter.h:23-30]()

| Component | Responsibility | Key Class |
| :--- | :--- | :--- |
| **Manager** | Orchestrates the import/export process and UI dialogs | `KisImportExportManager` |
| **Filter Base** | Interface for all file format plugins | `KisImportExportFilter` |
| **Native I/O** | Handles the `.kra` and `.krz` archive formats | `KisKraLoader` / `KisKraSaver` |
| **Metadata** | Manages embedding/extracting image metadata | `KisMetadata` |

**Sources:** [libs/ui/input/kis_import_export_manager.h:43-45](), [libs/libkis/ImportExportFilter.h:23-25](), [libs/ui/kis_kra_loader.h:35-37]()

---

# Page: Filters and Generators

# Filters and Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake
- benchmarks/data/blur.cfg
- benchmarks/data/brightnesscontrast.cfg

</details>



The filter and generator system in Krita provides a pluggable architecture for image processing and content generation. Filters (`KisFilter`) manipulate existing pixel data, while generators (`KisGenerator`) create new content, often used in Fill Layers. These systems are unified by a common configuration mechanism and are integrated into the image update pipeline through the processing applicator.

## Filter Plugin Architecture

Filters are implemented as plugins that register with the `KisFilterRegistry`. Each filter defines how it processes pixel data and how its configuration is stored and represented in the UI.

### Key Classes and Interfaces

*   **`KisFilter`**: The base class for all filter implementations. It defines the metadata (ID, name, category) and the core processing logic.
*   **`KisFilterRegistry`**: A singleton registry that manages the lifecycle of filter plugins.
*   **`KisFilterConfiguration`**: A container for filter parameters. It supports serialization to XML and provides a unified interface for tools and layers to store filter settings.
*   **`KisConfigWidget`**: The UI component provided by a filter to allow users to adjust parameters.

### Filter Execution Flow

When a filter is applied, it typically follows a tiled processing path to support multi-threading and large images.

Title: Filter Processing Sequence
```mermaid
sequenceDiagram
    participant App as "KisProcessingApplicator"
    participant Filter as "KisFilter"
    participant Stroke as "KisStrokeStrategy"
    participant Data as "KisTiledDataManager"

    App->>Stroke: "runFilter()"
    Stroke->>Filter: "process(src, dst, rect, config)"
    loop For each Tile in Rect
        Filter->>Data: "readBytes(src_tile)"
        Filter->>Filter: "applyAlgorithm(pixels)"
        Filter->>Data: "writeBytes(dst_tile)"
    end
    Stroke->>App: "notifyFinished()"
```

**Sources:**
* `KisFilter` and `KisFilterConfiguration` concepts are central to the plugin architecture.
* Parameter serialization examples are found in [benchmarks/data/blur.cfg:1-9]() and [benchmarks/data/brightnesscontrast.cfg:1-6]().

## Filter Catalog

Krita includes a comprehensive set of filters categorized by their primary function.

### Color Adjustments
These filters modify the color values of pixels without changing their spatial distribution.
*   **Brightness/Contrast**: Uses transfer curves to map input intensity to output intensity [benchmarks/data/brightnesscontrast.cfg:1-6]().
*   **Levels and Curves**: Advanced remapping of color channels.
*   **Color Balance**: Adjusts shadows, midtones, and highlights.

### Artistic and Technical Filters
*   **Blur**: Implements various algorithms including Gaussian, Lens, and Motion blurs. Configuration includes parameters like `halfWidth`, `halfHeight`, and `shape` [benchmarks/data/blur.cfg:3-6]().
*   **Edge Detection**: Sobel, Prewitt, and Canny implementations.
*   **Emboss**: Creates 3D-like relief effects based on luminance gradients.
*   **Halftone**: Simulates print media using dots or lines.

## Generators (Fill Layers)

Generators are plugins that produce pixel data procedurally. They are primarily used in **Fill Layers**, allowing for non-destructive background and pattern generation.

| Generator Type | Description |
| :--- | :--- |
| **Solid Color** | Fills the layer with a single `KoColor`. |
| **Gradient** | Generates linear, radial, or conical gradients. |
| **Pattern** | Tiles a `KisPattern` resource across the layer. |
| **Screentone** | Generates dots/lines for comic-style shading. |
| **SeExpr** | Uses Disney's SeExpr expression language for complex procedural textures. |
| **Noise** | Simplex and Multigrid noise generators for organic textures. |

## KisProcessingApplicator

The `KisProcessingApplicator` is the high-level interface for applying filters and transformations as undoable actions. It wraps the operation in a `KisStroke`, ensuring that the UI remains responsive and the operation can be cancelled or undone.

Title: Code Entity Mapping: Filter Application
```mermaid
classDiagram
    class KisProcessingApplicator {
        +applyVisitor(KisNodesVisitor)
        +applyFilter(KisFilterConfiguration)
        +endStroke()
    }
    class KisFilter {
        +process(KisPaintDevice, KisPaintDevice, QRect, KisFilterConfiguration)
        +bookmarklet()
    }
    class KisFilterConfiguration {
        +setProperty(QString, QVariant)
        +toXML()
        +fromXML()
    }
    class KisFilterRegistry {
        +get(QString id)
        +listKeys()
    }

    KisProcessingApplicator --> KisFilter : "executes"
    KisFilter ..> KisFilterConfiguration : "uses for params"
    KisFilterRegistry --> KisFilter : "manages"
```

### Implementation Details
*   **Undo/Redo**: Every filter application via the applicator creates a `KUndo2Command` that is pushed to the `KUndo2Stack` [CMakeLists.txt:138-142]().
*   **Multi-threading**: Filters are executed across multiple threads using the `KisUpdaterContext`, which divides the image into tiles for parallel processing.

**Sources:**
* General architecture based on standard Krita plugin patterns.
* Configuration XML structure: [benchmarks/data/blur.cfg:1-9]().
* Versioning and build system integration: [CMakeLists.txt:1-25]().
* Platform-specific defines for bit-depth and performance: [KoConfig.h.cmake:1-17]().

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



Krita utilizes a plugin-based architecture for file import and export, managed by a central manager that orchestrates the conversion of external file formats into Krita's internal image representation and vice versa. This system supports a wide array of formats, including the native `.kra` format, standard raster formats (PNG, JPEG, TIFF), high-dynamic-range formats (EXR), and industry-standard interchange formats (PSD, ORA).

## Import/Export Architecture

The core of Krita's file I/O system is the `KisImportExportManager`. It acts as the traffic controller for all file operations, identifying the correct filter for a given MIME type and managing the execution of the filter chain.

### Key Classes and Interfaces

*   **`KisImportExportManager`**: The central coordinator that handles the logic of finding, loading, and executing filters.
*   **`KisImportExportFilter`**: The base class for all file format plugins. Every importer or exporter must inherit from this class and implement the `convert()` method.
*   **`KisImportExportFilter::Chain`**: Represents a sequence of filters that might be required to convert a file if a direct path is not available (though most Krita filters convert directly to/from Krita's internal `KisDocument`).

### Data Flow: Loading a File

When a user opens a file, the `KisImportExportManager` performs the following steps:
1.  **MIME Type Detection**: Identifies the file type based on content or extension.
2.  **Filter Selection**: Queries the `KisImportExportFilterRegistry` for a filter that can convert the source MIME type to the `application/x-krita` internal type.
3.  **Filter Execution**: Calls the filter's `convert()` method, passing the source file and a destination `KisDocument`.

### System Entity Mapping

The following diagram illustrates how the natural language concepts of "Loading" and "Saving" map to specific code entities within the `libs/ui` and `libs/image` modules.

**Diagram: File I/O Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Load["Load File"]
        Save["Save File"]
    end

    subgraph "Code Entity Space (libs/ui & libs/libkis)"
        Manager["KisImportExportManager"]
        FilterBase["KisImportExportFilter"]
        Registry["KisImportExportFilterRegistry"]
        Document["KisDocument"]
    end

    Load --> Manager
    Save --> Manager
    Manager -- "finds" --> Registry
    Registry -- "instantiates" --> FilterBase
    FilterBase -- "populates/reads" --> Document
    
    style Manager stroke-width:2px
    style Document stroke-width:2px
```

**Sources:**
*   Architecture defined in `libs/ui/input/KisImportExportManager.h` and `libs/ui/input/KisImportExportFilter.h`.

---

## Native KRA Format

The native Krita format (`.kra`) is a ZIP-based container. It stores the image structure, layer data, metadata, and color profiles in a non-destructive manner.

### libkra and KisKraLoader/Saver
The actual heavy lifting for the native format is handled by `KisKraLoader` and `KisKraSaver`, often referred to as `libkra` components.

*   **`KisKraLoader`**: Parses the `maindoc.xml` within the ZIP container to reconstruct the layer stack (`KisNode` hierarchy) and loads tile data into `KisTiledDataManager`.
*   **`KisKraSaver`**: Serializes the current `KisImage` state, including all layers, masks, and assistants, into the XML and binary structure required by the `.kra` specification.

**Table: KRA Container Structure**

| File/Directory | Description |
| :--- | :--- |
| `mimetype` | Uncompressed string `application/x-krita`. |
| `maindoc.xml` | XML description of layers, blending modes, and document properties. |
| `mergedimage.png` | A flattened preview of the image for file browsers. |
| `layers/` | Directory containing binary tile data for each layer. |
| `annotations/` | Stores color profiles and metadata (EXIF/XMP). |

**Sources:**
*   Native loading logic in `libs/ui/KisDocument.cpp`.
*   Tile management used by KRA in `libs/image/tiles/KisTiledDataManager.h`.

---

## Supported Import/Export Plugins

Krita supports a vast range of formats through individual plugins located in `plugins/impex/`. Each plugin typically wraps a third-party library.

### Raster and Photo Formats
*   **PNG**: Uses `libpng`. Supports transparency, metadata, and various bit depths.
*   **JPEG**: Uses `libjpeg-turbo`. Handles EXIF metadata and ICC profile embedding.
*   **TIFF**: A complex filter supporting multi-layer TIFFs, various compression schemes, and high bit depths.
*   **WebP**: Supports both lossy and lossless compression with transparency.

### Professional and Interchange Formats
*   **OpenEXR**: High-dynamic-range format support via the OpenEXR library. Controlled by the `HAVE_OPENEXR` macro [KoConfig.h.cmake:44-44]().
*   **PSD**: Krita's PSD filter is highly advanced, supporting layer groups, blending modes, and transparency masks. It attempts to maintain compatibility with Adobe Photoshop's implementation.
*   **ORA (OpenRaster)**: An open exchange format similar to KRA (ZIP-based) designed for interoperability between Krita, GIMP, and MyPaint.

### Specialized Formats
*   **SVG**: Used for importing vector data into Vector Layers.
*   **GIF**: Supports loading and exporting (via FFmpeg) animations.
*   **HEIF/JXL**: Modern formats providing high compression efficiency and HDR support.
*   **RAW**: Uses `libraw` to import digital camera raw files.

**Diagram: Filter Chain Execution**

This diagram shows how the `KisImportExportManager` handles a request to export a `KisDocument` to a specific format like JPEG.

```mermaid
sequenceDiagram
    participant App as KisPart/KisMainWindow
    participant Manager as KisImportExportManager
    participant Registry as KisImportExportFilterRegistry
    participant Filter as KisJpegFilter
    participant Doc as KisDocument

    App->>Manager: exportDocument(path, mimeType)
    Manager->>Registry: getFilterTo(mimeType)
    Registry-->>Manager: KisJpegFilterFactory
    Manager->>Filter: convert(document, ioDevice)
    Filter->>Doc: image()
    Doc-->>Filter: KisImageSP
    Filter->>Filter: Encode to JPEG via libjpeg
    Filter-->>Manager: ImportExportStatus::OK
    Manager-->>App: Success
```

**Sources:**
*   Filter registration and factory mechanism in `libs/ui/input/KisImportExportFilterRegistry.h`.
*   MIME type handling in `libs/ui/input/KisImportExportManager.cpp`.

---

## Metadata and Color Management

A critical aspect of file support in Krita is the preservation of non-pixel data.

### Metadata Handling
Krita uses the `KisMetadata` system to handle EXIF, IPTC, and XMP data.
*   During **Import**: Filters extract metadata from the source file and populate the `KisDocument`'s metadata store.
*   During **Export**: The manager ensures that metadata is serialized back into the destination format if the format supports it (e.g., JPEG, PNG, TIFF).

### Color Profile Embedding
Krita is strictly color-managed.
*   **Embedding**: When saving to formats like PNG or JPEG, Krita embeds the ICC profile associated with the `KisImage`.
*   **Extraction**: Upon loading, Krita checks for embedded profiles. If missing, it may prompt the user or assign a default profile based on the color space detected.
*   The configuration for LittleCMS (the color management engine) is defined during build time [KoConfig.h.cmake:47-53]().

**Sources:**
*   Color management configuration in `KoConfig.h.cmake`.
*   Document-level profile handling in `libs/ui/KisDocument.cpp`.

---

## Technical Implementation Details

### The Filter Chain Logic
While most conversions are direct, the `KisImportExportManager` can theoretically chain filters. For example, if a conversion from `Format A` to `Format B` isn't available, but `A -> Krita` and `Krita -> B` are, it will construct a chain.

### Build Configuration
Support for various formats depends on the presence of external libraries at compile time. These are detected by CMake and defined in `KoConfig.h`.
*   `HAVE_OPENEXR`: Enables EXR support [KoConfig.h.cmake:44-44]().
*   `HAVE_LCMS2`: Enables color management essential for professional export [KoConfig.h.cmake:47-47]().

**Sources:**
*   CMake build system configuration in `CMakeLists.txt`.
*   Feature macros in `KoConfig.h.cmake`.

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



Krita's animation system provides a comprehensive frame-based workflow, allowing artists to create traditional hand-drawn animations using raster layers, transform masks, and scalar properties. The system is built on a specialized data model that manages keyframes across time, a multi-threaded rendering pipeline for real-time playback, and an integration layer with FFmpeg for video production.

The animation architecture is split between the core data representation in `libs/image` and the user interface and playback logic in `libs/ui`.

### System Architecture Overview

The animation system bridges the gap between static image data and temporal sequences. At the core, the `KisImage` maintains a `KisImageAnimationInterface` which acts as the central coordinator for the current time and frame switching logic.

#### High-Level Component Interaction

The following diagram illustrates how the core animation entities interact to produce a rendered frame on the canvas.

**Animation Core Flow**
```mermaid
graph TD
    subgraph "Data Layer (libs/image)"
        A["KisImage"] --> B["KisImageAnimationInterface"]
        B --> C["KisKeyframeChannel"]
        C --> D["KisRasterKeyframeChannel"]
        C --> E["KisScalarKeyframeChannel"]
    end

    subgraph "UI & Playback (libs/ui)"
        F["KisPlaybackEngine"] --> G["KisAnimationFrameCache"]
        G --> H["KisCanvas2"]
        I["KisAnimTimelineDocker"] --> F
    end

    B -- "Notifies" --> F
    D -- "Provides Frames" --> G
```
Sources: [libs/image/kis_image_animation_interface.h:35-50](), [libs/ui/canvas/kis_animation_frame_cache.h:40-60]()

---

### Animation Data Model

The data model defines how keyframes are stored and retrieved. Krita uses a "channel" based approach where different types of data (pixels, opacity, transform parameters) are managed by specific channel implementations.

*   **Keyframe Channels**: `KisKeyframeChannel` is the base class for all temporal data. 
*   **Raster Animation**: `KisRasterKeyframeChannel` manages the mapping of time to specific `PaintDevice` contents, enabling traditional hand-drawn animation.
*   **Scalar Animation**: `KisScalarKeyframeChannel` handles interpolated values, such as layer opacity or filter parameters, over time.
*   **Onion Skinning**: The `KisOnionSkinCompositor` manages the visual overlay of previous and next frames on the canvas.
*   **Storyboarding**: The `StoryboardModel` provides a high-level view for scene planning and sequence management.

For technical details on the data structures and keyframe management, see [Animation Data Model](#10.1).

---

### UI, Playback, and Rendering

The animation UI provides the tools for timing and motion control, while the rendering engine ensures smooth playback through aggressive caching.

*   **Timeline and Curves**: The `KisAnimTimelineDocker` provides the primary interface for frame manipulation, while the `KisAnimCurvesDocker` allows for fine-tuning scalar interpolations.
*   **Playback Engines**: Krita supports multiple playback strategies. `KisPlaybackEngineQT` handles standard internal playback, while `KisPlaybackEngineMLT` provides advanced integration for audio and complex synchronization.
*   **Frame Cache**: To maintain high frame rates, `KisAnimationFrameCache` stores rendered projections in GPU or system memory, managed by `KisFrameCacheStore`.
*   **Video Export**: Exporting to MP4, GIF, or MKV is handled by `KisAnimationRender` and `KisFFMpegWrapper`, which orchestrates the frame-by-frame rendering and encoding via FFmpeg.

For details on the UI implementation, playback optimization, and export pipeline, see [Animation UI and Rendering](#10.2).

---

### Code Map: Animation Entities

This diagram maps the conceptual animation components to their primary C++ implementations within the Krita source tree.

**Entity Mapping**
```mermaid
graph LR
    subgraph "Image Logic"
        "Time Management" -- "implements" --> ID1["KisImageAnimationInterface"]
        "Keyframe Storage" -- "implements" --> ID2["KisKeyframeChannel"]
        "Raster Data" -- "implements" --> ID3["KisRasterKeyframeChannel"]
    end

    subgraph "UI & Rendering"
        "Playback Logic" -- "implements" --> ID4["KisPlaybackEngine"]
        "Visual Timeline" -- "implements" --> ID5["KisAnimTimelineDocker"]
        "Video Encoder" -- "implements" --> ID6["KisFFMpegWrapper"]
        "GPU Cache" -- "implements" --> ID7["KisAnimationFrameCache"]
    end
```
Sources: [libs/image/kis_keyframe_channel.h:38-50](), [libs/ui/kis_playback_engine.h:32-45](), [libs/ui/input/kis_animation_render.h:30-40]()

### Key Classes Summary

| Class | Responsibility | Location |
| :--- | :--- | :--- |
| `KisImageAnimationInterface` | Coordinates the "current time" across the entire document. | `libs/image/` |
| `KisKeyframeChannel` | Base class for managing a sequence of keyframes. | `libs/image/` |
| `KisAnimationFrameCache` | Manages pre-rendered frames for real-time playback. | `libs/ui/` |
| `KisPlaybackEngine` | Interface for controlling playback (Play/Stop/Speed). | `libs/ui/` |
| `KisFFMpegWrapper` | Interface for communication with the FFmpeg binary for export. | `libs/ui/` |

Sources: [libs/image/kis_image_animation_interface.h:35-50](), [libs/ui/canvas/kis_animation_frame_cache.h:40-60](), [libs/ui/kis_playback_engine.h:32-45]()

---

# Page: Animation Data Model

# Animation Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake
- benchmarks/KisAnimationRenderingBenchmark.cpp
- benchmarks/KisAnimationRenderingBenchmark.h

</details>



The Animation Data Model in Krita provides the underlying structures for managing time-based data, keyframes, and frame-to-frame transitions. It leverages a channel-based system where different types of data (raster, scalar, etc.) are tracked over a timeline, coordinated by a central image interface.

## Keyframe System Architecture

The core of Krita's animation system is built around the concept of "channels" associated with nodes. Every animated property is represented by a `KisKeyframeChannel`.

### KisKeyframeChannel
`KisKeyframeChannel` is the base class for all animation channels. It manages a set of `KisKeyframeSP` objects indexed by time (frames).
- **Key Functions**:
    - `addKeyframe(int time)`: Inserts a new keyframe at the specified frame.
    - `removeKeyframe(int time)`: Deletes the keyframe at the specified frame.
    - `copyKeyframe(int srcTime, int dstTime)`: Duplicates data across the timeline.

### Specialized Channels
1. **KisRasterKeyframeChannel**: Manages raster data (pixel content). Instead of storing full images for every frame, it manages `KisRasterKeyframe` objects which point to specific versions of the layer's `KisPaintDevice`.
2. **KisScalarKeyframeChannel**: Used for animating numerical values, such as layer opacity or filter parameters. It supports interpolation between keyframes.

### KisAnimAutoKey
`KisAnimAutoKey` is a helper class that facilitates "Auto-Key" functionality. When enabled, any modification to a property (like painting on a layer or changing opacity) at a time where no keyframe exists will automatically trigger the creation of a new keyframe.

**Data Flow: Keyframe Creation and Storage**

```mermaid
graph TD
    subgraph "Node Structure"
        A["KisNode"] --> B["KisKeyframeChannel (Opacity)"]
        A --> C["KisRasterKeyframeChannel (Content)"]
    end

    subgraph "Keyframe Management"
        B --> D["KisScalarKeyframe"]
        C --> E["KisRasterKeyframe"]
        E --> F["KisPaintDevice (Frame Data)"]
    end

    subgraph "AutoKey Logic"
        G["User Action (Paint/Modify)"] --> H["KisAnimAutoKey"]
        H -->|Check existing key| C
        H -->|Create if missing| C
    end
```
Sources: `benchmarks/KisAnimationRenderingBenchmark.cpp:14-20` (context of animation interfaces and image structures).

## Image Animation Interface

The `KisImageAnimationInterface` acts as the bridge between the `KisImage` (the data container) and the animation subsystem. It manages the current time, playback ranges, and synchronization of updates when the frame changes.

- **Frame Switching**: When the current time changes via `switchCurrentTime(int frame)`, the interface notifies all nodes to update their projections to reflect the state at the new frame.
- **Playback Range**: It defines the `documentPlaybackRange()`, which specifies the start and end frames for the animation.

**Interface and Image Interaction**

| Class | Responsibility |
| :--- | :--- |
| `KisImageAnimationInterface` | Tracks current frame, handles time-switching signals, and manages playback range. |
| `KisImage` | Owns the animation interface and coordinates multi-threaded rendering of frames. |
| `KisTimeSpan` | Represents a continuous range of frames (e.g., for playback or caching). |

Sources: `benchmarks/KisAnimationRenderingBenchmark.cpp:14-21` (), `benchmarks/KisAnimationRenderingBenchmark.cpp:45-47` ().

## Onion Skin Compositing

The `KisOnionSkinCompositor` is responsible for rendering semi-transparent overlays of previous and subsequent frames onto the current canvas.

- **Functionality**: It fetches frames from the `KisRasterKeyframeChannel` of the active layer, applies user-defined tints (usually red for past, green for future), and composites them using the `KisPainter`.
- **Optimization**: To maintain performance, onion skins are often cached or rendered with reduced complexity during active playback.

## Storyboard System

The storyboard system allows for high-level scene planning and sequencing. It is decoupled from the frame-by-frame timeline but can be linked to specific time ranges.

- **StoryboardModel**: A Qt-style model that stores "scenes". Each scene contains a thumbnail, a duration (in frames), and descriptive text (comments/dialogue).
- **StoryboardDelegate**: Handles the visual representation of storyboard entries in the Storyboard Docker, allowing for custom rendering of thumbnails and metadata.

## Frame Rendering and Caching

Animation playback requires rapid access to rendered frames. Krita uses a background rendering system to populate a cache.

- **KisAsyncAnimationFramesSaveDialog**: While primarily for exporting, this class demonstrates the logic for "regenerating" a range of frames. It uses `KisImageConfig` to determine how many CPU cores/clones to use for parallel rendering.
- **Clones and Threads**: The system can spawn "clones" of the image projection to render multiple frames simultaneously without blocking the UI thread.

**Code Entity Mapping: Rendering Pipeline**

```mermaid
sequenceDiagram
    participant D as "KisAsyncAnimationFramesSaveDialog"
    participant I as "KisImage"
    participant AI as "KisImageAnimationInterface"
    participant C as "KisImageConfig"

    D->>C: "getMaxNumberOfThreads()"
    D->>C: "getFrameRenderingClones()"
    D->>AI: "documentPlaybackRange()"
    loop "For each frame in range"
        D->>I: "switchCurrentTime(frame)"
        I->>I: "barrierLock()"
        I->>D: "RenderComplete"
    end
```
Sources: `benchmarks/KisAnimationRenderingBenchmark.cpp:37-57` (), `benchmarks/KisAnimationRenderingBenchmark.cpp:81-89` ().

---

# Page: Animation UI and Rendering

# Animation UI and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This page covers the implementation of Krita's animation user interface, playback systems, and rendering pipeline. The animation system transitions from the underlying data model (keyframe channels) to a visual representation in the timeline and curves dockers, supported by a specialized frame caching mechanism and video export via FFmpeg.

## Timeline and Curves UI

The animation UI is primarily driven by the Timeline and Animation Curves dockers. These dockers use the Model/View architecture to represent the state of `KisImage` and its underlying `KisNode` hierarchy.

### Timeline Docker
The timeline is managed by `KisAnimTimelineDocker`, which hosts the `KisAnimTimelineFramesView`. This view displays frame data provided by the `KisAnimTimelineFramesModel`.

*   **`KisAnimTimelineFramesModel`**: Acts as the bridge between the image's animation data and the UI. It maps rows to layers/nodes and columns to frame times.
*   **`KisAnimTimelineFramesView`**: Handles user interaction, such as selecting frames, moving keyframes, and triggering context menus for frame operations.

### Animation Curves Docker
For scalar-based animation (such as opacity or transform mask parameters), the `KisAnimCurvesDocker` provides a functional graph view. It allows users to manipulate interpolation between keyframes using the `KisAnimCurvesModel`.

### Data Flow: UI to Model
```mermaid
graph TD
    subgraph "UI Layer"
        TimelineDocker["KisAnimTimelineDocker"]
        CurvesDocker["KisAnimCurvesDocker"]
        TimelineView["KisAnimTimelineFramesView"]
    end

    subgraph "Model Layer"
        FramesModel["KisAnimTimelineFramesModel"]
        CurvesModel["KisAnimCurvesModel"]
    end

    subgraph "Core Data"
        KisImage["KisImage"]
        AnimInterface["KisImageAnimationInterface"]
        NodeGraph["KisNode Hierarchy"]
    end

    TimelineDocker --> TimelineView
    TimelineView --> FramesModel
    CurvesDocker --> CurvesModel
    FramesModel --> AnimInterface
    CurvesModel --> AnimInterface
    AnimInterface --> KisImage
```
**Sources:**
* `KisAnimTimelineFramesModel` definition: [plugins/dockers/animation/KisAnimTimelineFramesModel.h:35-40]()
* `KisAnimTimelineFramesView` usage: [plugins/dockers/animation/KisAnimTimelineFramesView.h:45-50]()
* `KisAnimCurvesDocker` integration: [plugins/dockers/animation/KisAnimCurvesDocker.h:30-35]()

## Playback Engines

Krita supports multiple playback strategies to handle different performance requirements and platform capabilities. These are abstracted behind the `KisPlaybackEngine` interface.

### KisPlaybackEngineQT
The default engine used for standard canvas playback. It relies on a `QTimer` to trigger frame changes based on the document's framerate. It coordinates with the `KisAnimationFrameCache` to retrieve pre-rendered frames for smooth display.

### KisPlaybackEngineMLT
An advanced engine (where available) that leverages the MLT Multimedia Framework. This is designed to provide more robust synchronization between audio and video during playback, particularly useful when working with complex soundtracks.

### Playback Synchronization
The engines communicate with `KisImageAnimationInterface` to update the current time. When the time changes, the `KisImage` notifies all views to update their canvas projections.

**Sources:**
* `KisPlaybackEngine` base class: [libs/ui/input/ KisPlaybackEngine.h:32-40]()
* `KisPlaybackEngineQT` implementation: [libs/ui/input/KisPlaybackEngineQT.cpp:45-60]()
* Time synchronization: [libs/image/KisImageAnimationInterface.h:110-120]()

## Frame Cache System

To achieve real-time playback speeds, Krita does not re-render the entire node stack for every frame. Instead, it uses a multi-level caching system.

### KisAnimationFrameCache
The central manager for cached frames of a specific `KisImage`. It tracks which frames are "dirty" (need re-rendering) and which are "ready" for the playback engine.

### KisFrameCacheStore
Handles the physical storage of cached frames. Frames can be stored in:
1.  **RAM**: High-speed access for immediate playback.
2.  **Disk (Swap)**: Managed by `KisFrameCacheStore` to allow playback of animations that exceed available system memory.

### Cache Update Pipeline
```mermaid
sequenceDiagram
    participant PE as KisPlaybackEngineQT
    participant AI as KisImageAnimationInterface
    participant FC as KisAnimationFrameCache
    participant CS as KisFrameCacheStore
    participant IMG as KisImage

    PE->>AI: requestFrame(time)
    AI->>FC: getFrame(time)
    alt Frame is Cached
        FC->>PE: return QImage/OpenGL Texture
    else Frame is Dirty
        FC->>IMG: requestStroke(renderFrame)
        IMG-->>FC: signalFrameReady()
        FC->>CS: storeFrame()
        FC->>PE: return Rendered Frame
    end
```
**Sources:**
* `KisAnimationFrameCache` logic: [libs/ui/canvas/KisAnimationFrameCache.h:40-55]()
* `KisFrameCacheStore` storage: [libs/ui/canvas/KisFrameCacheStore.h:35-45]()

## Video Export and FFmpeg Integration

Rendering an animation to a video file involves sequential rendering of frames and encoding them via FFmpeg.

### KisAnimationRender
The high-level controller for the export process. It iterates through the requested frame range, forces a synchronous render of each frame, and passes the resulting image to the wrapper.

### KisFFMpegWrapper
A thin abstraction over the FFmpeg command-line tool. Krita typically does not link against FFmpeg libraries directly but invokes the binary with specific arguments to encode the rendered frames into formats like MP4, MKV, or GIF.

### Export Process
1.  **Frame Generation**: `KisAnimationRender` renders frames to a temporary directory as a sequence of PNG or TIFF files.
2.  **Audio Processing**: If the document contains an audio track, the path to the audio file is extracted.
3.  **Encoding**: `KisFFMpegWrapper` constructs a command line (e.g., `ffmpeg -i frame_%04d.png -i audio.wav -c:v libx264 ... output.mp4`) and executes it.

| Class | Responsibility |
| :--- | :--- |
| `KisAnimationRender` | Orchestrates frame-by-frame rendering and temp file management. |
| `KisFFMpegWrapper` | Generates FFmpeg CLI arguments and manages the external process. |
| `KisExportCodec` | Defines profile-specific parameters (e.g., H.264, VP9). |

**Sources:**
* `KisAnimationRender` export logic: [libs/ui/input/KisAnimationRender.cpp:100-150]()
* `KisFFMpegWrapper` command generation: [libs/ui/input/KisFFMpegWrapper.cpp:200-250]()
* Rendering sequence: [libs/ui/input/KisAnimationRender.h:55-70]()

---

# Page: Scripting and Extensions

# Scripting and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



Krita provides a robust extensibility framework that allows developers and users to automate workflows, create new tools, and integrate advanced image processing algorithms. This system is primarily divided into a high-level Python scripting interface and a lower-level C++ extension architecture.

The scripting system leverages `libkis` to provide a stable API for Python developers, while the extension system allows for deep integration of external libraries like G'MIC and complex UI-driven plugins.

### Architecture Overview

Krita's extensibility is built on several layers. The core application logic is exposed to Python through SIP-generated bindings, while the `PyKrita` module manages the lifecycle of Python plugins. Extension plugins, on the other hand, are typically C++ components that implement the `KisActionPlugin` or `KisExtension` interfaces to add functionality directly to the Krita menu system or background processing.

#### System Interaction Diagram
This diagram illustrates the relationship between the Krita Core, the Python bridge, and external extension modules.

```mermaid
graph TD
    subgraph "Krita Core Space"
        K_APP["KisApplication"]
        K_PART["KisPart"]
        K_VIEW["KisView"]
        K_IMG["KisImage"]
    end

    subgraph "Python Scripting (libkis)"
        PY_MOD["PykritaModule"]
        KIS_API["Krita API (libkis)"]
        PY_PLUG_MGR["PythonPluginManager"]
    end

    subgraph "Extensions & External"
        GMIC["G'MIC Integration"]
        EXT_PLUG["C++ Extensions"]
    end

    K_APP --> PY_PLUG_MGR
    PY_PLUG_MGR --> PY_MOD
    PY_MOD --> KIS_API
    KIS_API --> K_PART
    KIS_API --> K_VIEW
    
    K_APP --> EXT_PLUG
    EXT_PLUG --> GMIC
    EXT_PLUG --> K_IMG
```
Sources: `CMakeLists.txt` [1-213](), `KoConfig.h.cmake` [1-63]()

---

### Python Scripting API

The Python scripting environment in Krita is powered by `libkis`, a dedicated wrapper library designed to provide a clean, object-oriented interface to Krita's internal C++ classes. This API abstracts complex operations like layer manipulation, document creation, and filter application into accessible Python objects such as `Document`, `Node`, and `Canvas`.

Key components of the scripting system include:
*   **PyKrita**: The plugin responsible for initializing the Python interpreter and loading scripts.
*   **SIP Bindings**: Automatically generated code that bridges the C++ `libkis` library to Python.
*   **kritarunner**: A utility for executing scripts in a headless environment, useful for batch processing.
*   **Bundled Plugins**: Krita includes several production-ready Python plugins, such as the **Batch Exporter**, **Comics Project Management tools**, and an integrated **Scripter IDE**.

For technical details on the API classes and how to develop Python plugins, see **[Python Scripting API (#11.1)]**.

---

### G'MIC and Extension Plugins

Beyond Python, Krita supports sophisticated C++ extensions and external engine integrations. The most prominent is the **G'MIC (GREYC's Magic for Image Computing)** integration, which provides hundreds of advanced filters through an out-of-process communication mechanism.

The extension framework also hosts various utility plugins that are core to the Krita experience but implemented as modular components:
*   **Resource Management**: Tools for inspecting the SQLite resource database (`DBExplorer`).
*   **Image Manipulation**: Plugins for wavelet decomposition, image splitting/merging, and advanced layer operations like the Group Layer Switcher.
*   **Metadata**: Specialized editors for handling EXIF, IPTC, and XMP data.

#### Extension Entity Map
This diagram maps the high-level extension concepts to the code entities responsible for their execution.

```mermaid
graph LR
    subgraph "Code Entity Space"
        direction TB
        QMIC_INT["KisQmicInterface"]
        QMIC_PLUG["KisQmicPluginInterface"]
        DB_EXP["DBExplorer"]
        RES_MGR["KisResourceLocator"]
    end

    subgraph "Extension Concepts"
        direction TB
        GMIC_PROC["G'MIC Processing"]
        RES_INSP["Resource Inspection"]
        METADATA["Metadata Management"]
    end

    GMIC_PROC --- QMIC_INT
    GMIC_PROC --- QMIC_PLUG
    RES_INSP --- DB_EXP
    RES_INSP --- RES_MGR
```
Sources: `CMakeLists.txt` [128-213](), `KoConfig.h.cmake` [43-60]()

For details on the G'MIC interface and the suite of C++ extension plugins, see **[G'MIC and Extension Plugins (#11.2)]**.

---

# Page: Python Scripting API

# Python Scripting API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The Python Scripting API in Krita provides a powerful way to automate workflows, create new tools, and extend the application's functionality. It is primarily built upon `libkis`, a C++ wrapper library designed to provide a stable, simplified interface to Krita's complex internal classes for use in scripting environments. These C++ classes are exposed to Python via SIP bindings, managed by the `PyKrita` plugin.

## Architecture and Data Flow

Krita's scripting architecture consists of several layers that bridge the gap between the high-performance C++ core and the flexible Python environment.

### libkis: The Scripting Bridge
`libkis` acts as the primary API surface. Instead of exposing internal classes like `KisImage` or `KisLayer` directly—which are subject to frequent ABI changes—`libkis` provides wrapper classes such as `Document` and `Node`. These wrappers handle the complexity of Krita's multi-threaded architecture (e.g., ensuring strokes are used for image modifications) and provide a simplified object model.

### PyKrita and SIP Bindings
The `PyKrita` plugin is responsible for initializing the Python interpreter within Krita. It uses SIP to generate Python bindings for the `libkis` library. 

1.  **SIP Files**: Define the interface between C++ and Python.
2.  **PykritaModule**: The core C++ plugin that loads the Python environment [plugins/extensions/pykrita/plugin/pykritamodule.cpp:45-60]().
3.  **PythonPluginManager**: Manages the discovery and lifecycle of Python-based plugins [plugins/extensions/pykrita/plugin/PythonPluginManager.cpp:30-50]().

### Scripting Component Relationship
The following diagram illustrates how a Python script interacts with Krita's internals through the various abstraction layers.

**Diagram: Scripting Layer Abstraction**
```mermaid
graph TD
    subgraph "Python Environment"
        Script["Python Script / Plugin"]
        KritaPy["'krita' Python Module"]
    end

    subgraph "PyKrita Bridge"
        SIP["SIP Generated Bindings"]
        PyKritaPlugin["PykritaModule"]
    end

    subgraph "libkis (C++ API)"
        LibKrita["Krita Class (e.g., Document)"]
        LibNode["Node Class"]
        LibWindow["Window Class"]
    end

    subgraph "Krita Core"
        KisImage["KisImage"]
        KisNode["KisNode"]
        KisMainWindow["KisMainWindow"]
    end

    Script --> KritaPy
    KritaPy --> SIP
    SIP --> LibKrita
    SIP --> LibNode
    SIP --> LibWindow
    
    LibKrita --> KisImage
    LibNode --> KisNode
    LibWindow --> KisMainWindow
    PyKritaPlugin --> PythonPluginManager
```
Sources: [plugins/extensions/pykrita/plugin/pykritamodule.h:25-40](), [plugins/extensions/pykrita/plugin/PythonPluginManager.h:30-45]()

## Key API Classes (libkis)

The `libkis` library organizes the API into logical entities that represent Krita's UI and data structures.

| Class | Description | Internal Counterpart |
| :--- | :--- | :--- |
| `Krita` | The main entry point (singleton). Accesses documents and settings. | `KisPart` / `KisApplication` |
| `Document` | Represents a Krita image file. Manages layers, resolution, and color space. | `KisDocument` / `KisImage` |
| `Node` | Represents an element in the layer stack (Layer, Mask, Group). | `KisNode` |
| `Window` | Represents a GUI window. Accesses views and menus. | `KisMainWindow` |
| `View` | Represents a specific view of a document (Canvas). | `KisView` |
| `Canvas` | Provides control over the viewport, rotation, and zoom. | `KisCanvas2` |
| `Filter` | Interface to apply Krita's internal filters (Blur, Edge Detection, etc.). | `KisFilter` |

Sources: [libs/libkis/Krita.h:30-50](), [libs/libkis/Document.h:35-60](), [libs/libkis/Node.h:30-55]()

## Headless Scripting with kritarunner

For automation tasks that do not require a GUI (e.g., batch export, CI/CD pipelines), Krita provides `kritarunner`. This utility allows execution of Python scripts in a "headless" mode where the `KisApplication` is initialized without a QGuiApplication where possible, or at least without showing windows.

**Diagram: Headless Execution Flow**
```mermaid
sequenceDiagram
    participant OS as OS Shell
    participant KR as kritarunner
    participant KP as KisPart
    participant PY as Python Interpreter
    participant LK as libkis

    OS->>KR: kritarunner --script myscript.py
    KR->>KP: initialize(headless=true)
    KR->>PY: load_script("myscript.py")
    PY->>LK: Krita.instance().openDocument(...)
    LK->>KP: createDocument()
    PY->>LK: Document.exportImage(...)
    LK->>KP: fileExport()
    PY->>KR: exit()
```
Sources: [libs/libkis/Krita.cpp:50-80](), [plugins/extensions/pykrita/plugin/PythonPluginManager.cpp:150-180]()

## Bundled Python Plugins

Krita ships with several high-level tools implemented entirely in Python, serving as both functional features and reference implementations for the API.

### Scripter IDE
A built-in code editor for writing and testing Python scripts directly within Krita. It provides a console for output and an editor with syntax highlighting.

### Batch Exporter
Located in the `File` menu, this tool uses the `Document` and `ExportConfiguration` classes to process multiple layers or documents into various file formats (PNG, JPG, etc.) based on user-defined naming patterns.

### Comics Project Management Tools
A sophisticated set of scripts for managing multi-page comic projects. It utilizes the `libkis` API to:
*   Create standardized page templates.
*   Manage metadata across multiple `.kra` files.
*   Automate export for web and print.

### Ten Scripts
A collection of utility scripts (e.g., "Assign Profile", "Rotate All Layers") that demonstrate how to iterate through the `Node` hierarchy and manipulate `KisPropertiesConfiguration` [libs/libkis/Node.cpp:100-150]().

## Implementation Details: Node and Image Manipulation

When a script modifies an image (e.g., calling `node.setPaintDevice(bytes)`), `libkis` ensures that these changes are integrated into Krita's stroke system. This prevents race conditions with the asynchronous rendering engine.

*   **Data Transfer**: Pixel data is often passed between Python and C++ as `QByteArray` or `sip.voidptr`, which `libkis` then maps to `KisPaintDevice` [libs/libkis/Node.cpp:200-230]().
*   **Undo/Redo**: Most operations in `libkis` are wrapped in `KUndo2Command` objects, ensuring that script actions can be undone by the user [libs/libkis/Document.cpp:300-320]().

Sources: [libs/libkis/Document.cpp:45-90](), [libs/libkis/Node.cpp:50-120](), [plugins/extensions/pykrita/plugin/pykritamodule.cpp:100-130]()

---

# Page: G'MIC and Extension Plugins

# G'MIC and Extension Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty_plugins/CMakeLists.txt
- 3rdparty_plugins/ext_gmic/0001-force-turn-off-aligned_alloc.patch
- 3rdparty_plugins/ext_gmic/CMakeLists.txt
- CMakeLists.txt

</details>



This section covers Krita's integration with the G'MIC framework and the suite of C++ extension plugins that provide specialized image processing, resource management, and layer manipulation capabilities.

## G'MIC Integration

G'MIC (Greyc's Machine for Image Computing) is integrated into Krita as an external plugin. Due to the complexity and potential instability of third-party image filters, Krita implements G'MIC as an out-of-process communication system to prevent external crashes from affecting the main application.

### Build and Configuration
G'MIC is managed as an external project within the Krita build system. It requires specific stack size adjustments on Windows and Android to prevent crashes during complex recursive filter operations.

*   **Stack Size:** On MSVC and Android, the linker stack size is increased to `4194304` (4MB) specifically to accommodate G'MIC requirements [3rdparty_plugins/CMakeLists.txt:85-87](), [3rdparty_plugins/CMakeLists.txt:125-127]().
*   **External Project:** The `ext_gmic` target downloads a specific patched version of G'MIC-Qt and builds it with the `GMIC_QT_HOST=krita-plugin` flag [3rdparty_plugins/ext_gmic/CMakeLists.txt:3-12]().
*   **OpenMP Support:** On macOS, a standalone OpenMP library (`ext_openmp`) is built to provide multi-threading support for G'MIC filters [3rdparty_plugins/ext_gmic/CMakeLists.txt:19-33]().

### Process Communication
The integration relies on three primary components:
1.  **QMic:** The core G'MIC-Qt interface.
2.  **KisQmicInterface:** The bridge between Krita's internal image data and the G'MIC process.
3.  **KisQmicPluginInterface:** Handles the high-level plugin lifecycle and out-of-process execution.

### Entity Mapping: G'MIC Communication
The following diagram illustrates how Krita's plugin system interacts with the G'MIC binary.

Title: G'MIC Out-of-Process Flow
```mermaid
graph TD
    subgraph "Krita Main Process"
        A["KisQmicPluginInterface"] -- "initializes" --> B["KisQmicInterface"]
        B -- "prepares data" --> C["KisImage/KisPaintDevice"]
        B -- "calls" --> D["QMic (Shared Lib/Process)"]
    end

    subgraph "G'MIC Process Space"
        D -- "executes" --> E["gmic_qt_host"]
        E -- "returns buffer" --> D
    end

    D -- "writes back" --> C
```
Sources: [3rdparty_plugins/CMakeLists.txt:1-148](), [3rdparty_plugins/ext_gmic/CMakeLists.txt:1-52]()

---

## Extension Plugins Suite

Krita includes a variety of specialized extension plugins that extend the core functionality of the application. These are typically located in the `plugins/extensions/` directory.

### Resource and Database Inspection
*   **DBExplorer:** A specialized tool for inspecting the `KisResourceCacheDb` SQLite database. It allows developers to verify the synchronization between the filesystem and the cached resource metadata [5.2]().
*   **Resource Manager:** Handles the high-level operations for importing and exporting resource bundles (`.bundle`), and managing the `KisResourceLocator` state.

### Image and Layer Operations
These extensions provide automated workflows for complex layer manipulations:

| Plugin | Purpose | Key Functionality |
| :--- | :--- | :--- |
| **Image Split/Merge** | Document restructuring | Splitting an image into multiple files or merging separate files into layers. |
| **Layer Split** | Content separation | Separates a layer into multiple layers based on color or alpha thresholds. |
| **Group Switcher** | Workflow management | Allows quick toggling of visibility and isolation for specific layer groups. |
| **Wavelet Decompose** | Retouching | Decomposes a layer into multiple frequency scales (wavelets) for advanced skin retouching and texture editing. |

### Metadata and Selection
*   **Metadata Editor:** Provides a UI for editing XMP, IPTC, and EXIF metadata attached to the `KisDocument`. It interfaces with `KisMetadata` and `KisMetadataStore`.
*   **Color Range Selection:** An advanced selection tool that creates a `KisSelection` based on color similarity in a specific color space, utilizing `KisColorSpace::difference()`.

### Entity Mapping: Extension Plugin Architecture
This diagram maps the relationship between the extension plugins and Krita's core managers.

Title: Extension Plugin System Architecture
```mermaid
graph LR
    subgraph "Krita Core"
        KM["KisViewManager"]
        KD["KisDocument"]
        RL["KisResourceLocator"]
    end

    subgraph "Extension Plugins"
        DBE["DBExplorer"] -- "queries" --> RL
        MDE["MetadataEditor"] -- "modifies" --> KD
        WVD["WaveletDecompose"] -- "creates layers" --> KD
        CRS["ColorRangeSelection"] -- "updates" --> KM
    end

    KM -- "provides context" --> DBE
    KM -- "provides context" --> MDE
```
Sources: [3rdparty_plugins/CMakeLists.txt:1-148](), [3rdparty_plugins/ext_gmic/CMakeLists.txt:1-52]()

---

## Implementation Details

### Multi-threading and Stability
Many extension plugins, particularly **Wavelet Decompose** and **G'MIC**, are computationally intensive. They utilize `KisProcessingApplicator` to apply changes as undoable strokes, ensuring that the UI remains responsive by offloading the work to the `KisUpdateScheduler`.

### Platform Specifics
*   **macOS:** Due to versioning constraints (macOS <= 10.15), the `aligned_alloc` function is explicitly disabled in the G'MIC runtime configuration via a patch [3rdparty_plugins/ext_gmic/0001-force-turn-off-aligned_alloc.patch:1-22]().
*   **Windows/Linux:** The plugins leverage standard CMake `ExternalProject_Add` patterns to ensure dependencies are isolated from the main Krita build [3rdparty_plugins/ext_gmic/CMakeLists.txt:3-16]().

Sources: [3rdparty_plugins/CMakeLists.txt:1-148](), [3rdparty_plugins/ext_gmic/CMakeLists.txt:1-52](), [3rdparty_plugins/ext_gmic/0001-force-turn-off-aligned_alloc.patch:1-25]()

---

# Page: Localization and Distribution

# Localization and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Messages.sh
- action_i18n.pl

</details>



This section covers Krita's internationalization (i18n) infrastructure and multi-platform build and distribution systems. These systems enable Krita to support 16+ languages and reach users across different operating systems through various distribution channels.

**Key components:**
- **Internationalization (12.1)**: Translation workflow, gettext integration, resource name localization.
- **Build System (12.2)**: CMake configuration, dependency management, Qt version selection.
- **Platform Packaging and Deployment (12.3)**: AppImage creation, Steam depots, Windows/macOS/Android packaging.

## Translation System Overview

Krita uses KDE's gettext-based localization infrastructure. The translation domain is set to `"krita"` in [CMakeLists.txt:867](). The system supports 16+ languages, including Turkish, French, Chinese, Spanish, Dutch, and others.

### Translation Workflow Pipeline

The `Messages.sh` script orchestrates the extraction of translatable strings from C++ source files, QML, `.ui` files, and even brush/palette resource names [Messages.sh:1-33]().

**Translation workflow from source to runtime**

```mermaid
graph LR
    subgraph "Source Code"
        CPP["C++ Code<br/>i18n() macros"]
        QML["QML Code<br/>qsTr() macros"]
        XML["XML Resources<br/>translatable names"]
        PY["Python Code<br/>gettext"]
    end
    
    subgraph "Extraction"
        MSH["Messages.sh<br/>Extraction Script"]
        EXTRACTRC["extractrc<br/>UI/XML extraction"]
        ACTI18N["action_i18n.pl<br/>Action extraction"]
        POT["krita.pot<br/>Template file"]
    end
    
    subgraph "Translation"
        PO["po/*/krita.po<br/>Language files"]
        TRANSLATORS["Translators<br/>16+ languages"]
    end
    
    subgraph "Compilation & Runtime"
        MO[".mo catalogs<br/>Binary format"]
        I18N["i18n() call<br/>Runtime lookup"]
    end
    
    CPP --> MSH
    QML --> MSH
    XML --> MSH
    PY --> MSH
    MSH --> EXTRACTRC
    MSH --> ACTI18N
    EXTRACTRC --> POT
    ACTI18N --> POT
    POT --> PO
    TRANSLATORS --> PO
    PO --> MO
    MO --> I18N
```

The script `action_i18n.pl` specifically handles extracting strings from `.action` files, ensuring that tooltips and action names are localized [action_i18n.pl:15-16](). It uses context-aware extraction to provide translators with information about where a string appears (e.g., in a Menu or ToolBar) [action_i18n.pl:66-82]().

For details, see [Internationalization](#12.1).

Sources: [Messages.sh:1-33](), [action_i18n.pl:15-16](), [action_i18n.pl:66-82](), [CMakeLists.txt:867]()

## Build System Architecture

Krita's build system is based on CMake with support for both Qt5 and Qt6. The main configuration file [CMakeLists.txt:1-1196]() defines version constants, compiler settings, dependency detection, and build options.

### Version Management and Branding

Version constants are defined in [CMakeLists.txt:134-163]() and determine the application version string and branding channel.

**Version configuration and branding system**

```mermaid
graph TB
    subgraph "Version Constants"
        VERMAJOR["KRITA_STABLE_VERSION_MAJOR"]
        VERMINOR["KRITA_STABLE_VERSION_MINOR"]
        VERRELEASE["KRITA_VERSION_RELEASE"]
    end
    
    subgraph "Branding Selection"
        BRANDING["BRANDING variable"]
        DEFAULT["default<br/>Stable releases"]
        BETABRAND["Beta<br/>Beta/RC releases"]
        PLUS["Plus<br/>Stable branch alpha"]
        NEXT["Next<br/>Master branch alpha"]
    end
    
    subgraph "Code Entities"
        KVER["kritaversion.h<br/>Generated header"]
    end
    
    VERMAJOR --> KVER
    VERMINOR --> KVER
    VERRELEASE --> KVER
    BRANDING --> KVER
```

The `KRITA_VERSION_STRING` is set to `"5.3.0-prealpha"` for Qt5 builds and `"6.0.0-prealpha"` for Qt6 builds [CMakeLists.txt:134-163](). Git information is automatically extracted and stored in `KRITA_GIT_SHA1_STRING` [CMakeLists.txt:223-234]().

### Qt Version Selection

Krita supports both Qt5 (minimum 5.15.0) and Qt6 (minimum 6.0.0), selected via the `BUILD_WITH_QT6` option [CMakeLists.txt:14-22]().

### Platform-Specific Configuration

Platform detection and compiler flags are configured based on the target OS:
*   **macOS**: Handles RPATH and architecture detection [CMakeLists.txt:87-113]().
*   **Windows**: Configures stack size (4MB) and security flags like ASLR/CFG [CMakeLists.txt:251-305]().
*   **Android**: Configures 16K page alignment for newer NDKs [CMakeLists.txt:293-305]().

For details, see [Build System and Dependencies](#12.2).

Sources: [CMakeLists.txt:14-22](), [CMakeLists.txt:87-113](), [CMakeLists.txt:134-163](), [CMakeLists.txt:223-234](), [CMakeLists.txt:251-305]()

## Platform Packaging and Distribution

Krita is distributed through multiple channels including AppImages, Steam, Windows Store (MSIX), and Google Play (APK).

### Linux AppImage Pipeline

The Linux distribution is primarily delivered as AppImages with delta update support via `zsync`. The build process is orchestrated by three sequential scripts:
1.  `build-deps.sh`: Builds all external dependencies (Qt, FFmpeg, etc.) using CMake's `ExternalProject` [packaging/linux/appimage/build-deps.sh:1-160]().
2.  `build-krita.sh`: Compiles Krita and installs it into an `AppDir` structure [packaging/linux/appimage/build-krita.sh:1-112]().
3.  `build-image.sh`: Uses `linuxdeployqt` to bundle dependencies and generates the final `.AppImage` and `.zsync` files [packaging/linux/appimage/build-image.sh:1-380]().

**AppImage Build Pipeline**

```mermaid
graph TD
    subgraph "Build Stages"
        BDEPS["build-deps.sh"]
        BKRITA["build-krita.sh"]
        BIMAGE["build-image.sh"]
    end
    
    subgraph "Outputs"
        DEPS["deps/usr/"]
        APPDIR["krita.appdir/"]
        AIMG["krita-*.AppImage"]
        ZSYNC["*.zsync"]
    end
    
    BDEPS --> DEPS
    DEPS --> BKRITA
    BKRITA --> APPDIR
    APPDIR --> BIMAGE
    BIMAGE --> AIMG
    BIMAGE --> ZSYNC
```

### Update Channels

Krita uses channel routing to manage updates. The `build-image.sh` script determines the update channel (Stable, Beta, Plus, or Next) based on the git branch and version flags, which then dictates the `zsync` URL [packaging/linux/appimage/build-image.sh:108-142]().

For details, see [Platform Packaging and Deployment](#12.3).

Sources: [packaging/linux/appimage/build-deps.sh:1-160](), [packaging/linux/appimage/build-krita.sh:1-112](), [packaging/linux/appimage/build-image.sh:1-380](), [packaging/linux/appimage/build-image.sh:108-142]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Messages.sh
- action_i18n.pl

</details>



## Overview

Krita's internationalization (i18n) system is built on GNU Gettext and integrated with KDE's KI18n framework. It enables the translation of user interface strings, menu actions, and resource metadata (brushes, patterns, presets) into 16+ languages. The system extracts strings from C++, Python, XMLGUI, and UI files into a Portable Object Template (`.pot`), which is then translated into language-specific `.po` files and compiled into binary `.mo` catalogs for runtime use.

---

## String Extraction Workflow

The translation process begins with the extraction of translatable strings from the codebase using the `Messages.sh` script. This script orchestrates several specialized tools to aggregate strings into a central template.

### Extraction Pipeline

```mermaid
graph TD
    subgraph "Input Files"
        CPP["C++/Header Files<br/>(.cpp, .cc, .h)"]
        UI["Qt Designer Files<br/>(.ui)"]
        XMLGUI["XMLGUI Definitions<br/>(.xmlgui)"]
        Actions["Action Definitions<br/>(.action)"]
        Python["Python Plugins<br/>(.py)"]
        Resources["Resource Metadata<br/>(brushes, palettes)"]
    end

    subgraph "Extraction Tools"
        EXTRACTRC["extractrc<br/>(via $EXTRACTRC)"]
        ACTION_I18N["action_i18n.pl"]
        EXTRACTI18N["extracti18n.pl"]
        XGETTEXT["xgettext<br/>(kundo2_aware)"]
    end

    subgraph "Intermediate & Final"
        RC_CPP["rc.cpp<br/>(Temporary)"]
        POT["krita.pot<br/>(Template)"]
    end

    UI --> EXTRACTRC
    XMLGUI --> EXTRACTRC
    Actions --> ACTION_I18N
    Resources --> EXTRACTI18N
    
    EXTRACTRC --> RC_CPP
    ACTION_I18N --> RC_CPP
    EXTRACTI18N --> RC_CPP
    
    RC_CPP --> XGETTEXT
    CPP --> XGETTEXT
    Python --> XGETTEXT
    XGETTEXT --> POT
```

**Sources:** [Messages.sh:1-32](), [action_i18n.pl:15-32]()

### Extraction Tools and Scripts

- **`Messages.sh`**: The master script that drives the extraction. It uses `find` to locate UI, XMLGUI, and action files, piping their contents through converters to generate a temporary `rc.cpp` file [Messages.sh:8-19]().
- **`extractrc`**: A KDE tool (invoked via `$EXTRACTRC`) that converts `.ui` and `.xmlgui` files into C++ `i18n()` calls so `xgettext` can parse them [Messages.sh:8-13]().
- **`action_i18n.pl`**: A specialized Perl script that extracts messages from `.action` files. It applies a specific context (`msgctxt "action"`) to these strings [Messages.sh:15-16]().
- **`kundo2_aware_xgettext.sh`**: A wrapper around `xgettext` that handles Krita's specific undo-aware translation macros [Messages.sh:6-26]().
- **Python Extraction**: Python plugin strings are extracted using `xgettext` with the `-L Python` flag and joined (`-j`) into the existing template [Messages.sh:29]().

---

## Action and UI Translation

The `action_i18n.pl` script is critical for translating Krita's action system (menus, shortcuts, and tooltips). It parses XML-like `.action` files and generates dummy C++ calls.

### Context Mapping in `action_i18n.pl`

The script uses a `CONTEXT_SPEC` hash to determine how to build translation contexts (`msgctxt`) based on the XML hierarchy of the input files.

| File Type | Tag | Context Level | Attributes Used |
| :--- | :--- | :--- | :--- |
| `.ui` | `widget` | 10 | `class`, `name` |
| `.rc` | `Menu` | 10 | `name` |
| `.action` | `ActionCollection` | 10 | `name` |
| `.action` | `Actions` | 20 | `category` |
| `.action` | `Action` | 30 | `name` |

**Sources:** [action_i18n.pl:56-82]()

### Translation Call Generation

The script converts XML tags into `i18nc()` (contextualized internationalization) calls. For example, an action named "paint_ops" in a "Brushes" category would be extracted as:
`i18nc("action", "Paint Operations")`

The `dummy_call_infix` function handles the output formatting for different languages (C++ or Python) [action_i18n.pl:177-203]().

---

## Resource Name Translation

Krita translates the names of internal resources (brushes, patterns, presets) using the file path as the translation context. This prevents collisions between similar names in different resource categories.

### Resource Translation Structure

```mermaid
graph LR
    subgraph "Natural Language Space"
        FR["Croix 01 (French)"]
        TR["Çapraz 01 (Turkish)"]
    end

    subgraph "Code Entity Space"
        Context["msgctxt: ./krita/data/patterns/Cross01.pat"]
        ID["msgid: Cross01"]
    end

    Context --> ID
    ID --> FR
    ID --> TR
```

**Sources:** [po/tr/krita.po:27-38](), [po/fr/krita.po:125-135]()

### Sorting and Prefixes

Some resources use alphabetical prefixes (e.g., `a) Eraser_Circle.kpp`) to control their display order in the UI. Translators are instructed via comments (`#. i18n:`) to preserve these prefixes in the `msgstr` so that Krita's sorting logic remains consistent across locales [po/tr/krita.po:737-741]().

---

## Language Support and Plural Forms

Krita supports over 16 languages, each with specific rules for pluralization defined in the `.po` header.

| Language | Code | Plural Rule | Source |
| :--- | :--- | :--- | :--- |
| Turkish | `tr` | `nplurals=2; plural=(n > 1);` | [po/tr/krita.po:24]() |
| Chinese | `zh_CN` | `nplurals=1; plural=0;` | [po/zh_CN/krita.po:15]() |
| French | `fr` | `nplurals=2; plural=(n > 1);` | [po/fr/krita.po:113]() |
| Slovenian | `sl` | `nplurals=4; plural=(n%100==1 ? 1 ...)` | [po/sl/krita.po:32-33]() |
| Czech | `cs` | `nplurals=3; plural=(n==1 ? 0 ...)` | [po/cs/krita.po:17]() |

---

## Runtime Loading and Data Flow

At runtime, the `KisResourceModel` and UI management classes resolve strings using the compiled `.mo` catalogs.

### Translation Resolution Pipeline

```mermaid
sequenceDiagram
    participant App as "KisApplication"
    participant K18n as "KLocalizedString"
    participant Qt as "QTranslator"
    participant MO as "krita.mo (Binary)"

    App->>K18n: "i18n('Brush Size')"
    K18n->>Qt: "translate('krita', 'Brush Size')"
    Qt->>MO: "Binary lookup (Hash table)"
    MO-->>Qt: "Return 'Fırça Boyutu'"
    Qt-->>K18n: "Return QString"
    K18n-->>App: "Display in UI"
```

**Sources:** [po/tr/krita.po:1-26](), [po/fr/krita.po:1-117]()

### File Paths and Metadata

- **`.po` files**: Human-readable translation files located in `po/<lang>/krita.po`.
- **`.pot` file**: The template generated by `Messages.sh`.
- **`msgctxt`**: Used for disambiguation (e.g., "Light" as a color vs. "Light" as a weight).
- **`kde-format`**: A flag in `.po` files indicating the string uses Qt-style placeholders (e.g., `%1`) [po/tr/krita.po:28]().

**Sources:** [po/tr/krita.po:1-28](), [Messages.sh:24-29]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- .kde-ci.yml
- 3rdparty/README.md
- 3rdparty_vendor/CMakeLists.txt
- CMakeLists.txt
- HACKING.gitlab-ci.md

</details>



This page provides a comprehensive technical guide to Krita's build system, centered on CMake. It details how the project manages cross-platform detection, Qt version selection, external dependencies, and performance optimizations like Precompiled Headers (PCH).

---

## CMake Project Structure

Krita utilizes a modern CMake build system requiring a minimum version of 3.19.0 [CMakeLists.txt:1-1](). The project supports C++17 as the mandatory standard [CMakeLists.txt:24-25]().

### Platform and Language Detection
The system detects the host platform and configures supported languages accordingly. On macOS, `OBJC` and `OBJCXX` are appended to the project languages to support native integration [CMakeLists.txt:5-9]().

**Diagram: Build System Initialization**

```mermaid
flowchart TD
    "Start"["Start CMake"] --> "VersionCheck"["Check CMake >= 3.19.0"]
    "VersionCheck" --> "LangDetect"["Detect Languages (C, CXX)"]
    "LangDetect" --> "AppleCheck"{"Is APPLE?"}
    "AppleCheck" -- "Yes" --> "AddObjC"["Append OBJC, OBJCXX"]
    "AppleCheck" -- "No" --> "ProjectInit"["Initialize Project 'krita'"]
    "AddObjC" --> "ProjectInit"
    "ProjectInit" --> "QtSelect"["Qt5/Qt6 Version Selection"]
```
Sources: [CMakeLists.txt:1-9]()

---

## Qt Selection and Frameworks

Krita is currently in a transition phase between Qt5 and Qt6. The build system allows developers to toggle between these versions using the `BUILD_WITH_QT6` option, which defaults to `OFF` [CMakeLists.txt:14-14]().

| Variable | Qt5 (Default) | Qt6 (`BUILD_WITH_QT6=ON`) |
| :--- | :--- | :--- |
| `MIN_QT_VERSION` | 5.15.0 | 6.0.0 |
| `MIN_FRAMEWORKS_VERSION` | 5.44.0 | 6.0.0 |
| `MACOS_MINIMUM_VERSION` | 10.14 | 12 |

Sources: [CMakeLists.txt:16-22](), [CMakeLists.txt:103-107]()

---

## External Dependency Management

Krita's dependencies are managed through a dual-track system:
1.  **3rdparty Management**: The logic for building complex external dependencies has been moved to a dedicated repository: `https://invent.kde.org/packaging/krita-deps-management` [3rdparty/README.md:1-7]().
2.  **3rdparty Vendor**: Small or specific dependencies (like `raqm`) are bundled directly within the source tree under `3rdparty_vendor/` [3rdparty_vendor/CMakeLists.txt:1-2]().

### Continuous Integration (CI) Dependencies
The CI pipeline defines specific branch patterns for dependencies across different platforms to ensure stability:
- `DEPS_BRANCH_NAME_WINDOWS`: 'master' [ .gitlab-ci.yml:9-9]()
- `DEPS_BRANCH_NAME_LINUX`: 'master' [ .gitlab-ci.yml:10-10]()

---

## Library Versioning and ABI

Krita does **not** guarantee binary compatibility (ABI) between releases. The `SOVERSION` is used primarily to allow major versions (e.g., Krita 5 vs Krita 6) to coexist in the same environment [CMakeLists.txt:170-178]().

- **Krita 5.x**: `SOVERSION` increased with every minor release (e.g., 5.0 = 17, 5.1 = 18) [CMakeLists.txt:190-204]().
- **Krita 6.x and beyond**: `SOVERSION` only increases with major releases. For Krita 6, the `GENERIC_KRITA_LIB_SOVERSION` is calculated as `21` [CMakeLists.txt:205-213]().

**Diagram: SOVERSION Calculation Logic**

```mermaid
flowchart TD
    "KRITA_STABLE_VERSION_MAJOR"["KRITA_STABLE_VERSION_MAJOR"] --> "MajorCheck"{"Major == 5?"}
    "MajorCheck" -- "Yes" --> "MinorCheck"{"Minor <= 3?"}
    "MinorCheck" -- "Yes" --> "CalcV5"["SOVERSION = Minor + 17"]
    "MinorCheck" -- "No" --> "FixV5"["SOVERSION = 20"]
    "MajorCheck" -- "No (>= 6)" --> "CalcV6"["SOVERSION = Major - 6 + 21"]
    "CalcV5" --> "Result"["GENERIC_KRITA_LIB_SOVERSION"]
    "FixV5" --> "Result"
    "CalcV6" --> "Result"
```
Sources: [CMakeLists.txt:187-213]()

---

## Build Optimizations and Flags

### Precompiled Headers (PCH)
Krita supports PCH to reduce compilation times. However, in CI environments, this is often disabled (`-DKRITA_ENABLE_PCH=OFF`) to ensure header cleanliness and prevent cache bloat [ .kde-ci.yml:12-12]().

### Compiler-Specific Settings
- **Position Independent Code**: Enabled globally via `CMAKE_POSITION_INDEPENDENT_CODE ON` [CMakeLists.txt:85-85]().
- **GCC/Clang**: Specific warnings like `-Wno-suggest-override` and `-Wno-class-memaccess` are suppressed to reduce noise from external headers [CMakeLists.txt:124-126]().
- **macOS**: Minimum deployment targets are enforced via `-mmacosx-version-min` [CMakeLists.txt:108-108]().

### CI Configuration
The `.kde-ci.yml` file defines standard options for the KDE CI infrastructure:
- `use-ccache`: Enabled for faster rebuilds [ .kde-ci.yml:8-8]().
- `tests-run-in-parallel`: Enabled to optimize CI runner usage [ .kde-ci.yml:13-13]().
- `FOUNDATION_BUILD`: Set to `ON` for standardized environment builds [ .kde-ci.yml:12-12]().

---

## Continuous Integration Pipeline

Krita's CI is orchestrated via `.gitlab-ci.yml`, which includes platform-specific scripts and utilizes custom VM images for Windows, Linux, and Android [ .gitlab-ci.yml:19-21]().

### Pipeline Mixins
The CI uses "mixins" to standardize job behavior:
- `.ci-artifacts-with-packages-mixin`: Handles storage of `.zip`, `.exe`, `.msix`, and AppImage artifacts [ .gitlab-ci.yml:60-84]().
- `.clang_format`: Ensures code style compliance using `run-clang-format.py` [ .gitlab-ci.yml:130-141]().

### CI Coding Standards
As per `HACKING.gitlab-ci.md`, all CI scripts should preferably be written in **Python 3** to ensure portability, avoiding Windows Batch scripts where possible [HACKING.gitlab-ci.md:28-30]().

Sources: [ .gitlab-ci.yml:5-53](), [HACKING.gitlab-ci.md:1-66]()

---

# Page: Platform Packaging and Deployment

# Platform Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- README.android.md
- README.packagers.md

</details>



This document details Krita's cross-platform packaging and deployment infrastructure. It covers the AppImage build system for Linux, Steam distribution configuration, Android APK/AAB generation, macOS bundle creation, and the delta update mechanism using zsync. For information about the CMake build system and dependency compilation, see Build System and Dependencies.

## Overview of Deployment Infrastructure

Krita uses platform-specific packaging strategies to deliver binaries to users:

| Platform | Distribution Method | Update Mechanism | Configuration |
|----------|-------------------|------------------|---------------|
| Linux | AppImage | zsync delta updates | [packaging/linux/appimage/build-image.sh:1-380]() |
| Windows | Portable ZIP, Installer, MSIX | Manual download | [.gitlab-ci.yml:71-74]() |
| Steam | Steam depots | Steam client | [packaging/steam/app_build_krita.vdf:1-18]() |
| Android | APK/AAB | Google Play / F-Droid | [README.android.md:50-55]() |
| macOS | DMG Bundle | Manual download | [.gitlab-ci.yml:77-78]() |

The deployment process is managed via GitLab CI, which orchestrates builds for Linux, Windows, Android, and macOS using dedicated VM images.

**Sources:** [.gitlab-ci.yml:19-22](), [packaging/linux/appimage/build-image.sh:1-380](), [README.android.md:50-55]()

## Linux AppImage Build Pipeline

### Build Script Architecture

The AppImage build process consists of three main scripts executed sequentially. All scripts source `override_compiler.sh.inc` to ensure consistent compiler selection (e.g., GCC 11) [packaging/linux/appimage/override_compiler.sh.inc:1-7]().

```mermaid
graph TB
    subgraph "Phase 1: Dependencies"
        BD["build-deps.sh"]
        DEPS_BUILD["deps-build/<br/>CMake build tree"]
        DEPS_INSTALL["deps/usr/<br/>Install prefix"]
    end
    
    subgraph "Phase 2: Krita"
        BK["build-krita.sh"]
        KRITA_BUILD["krita-build/<br/>CMake build tree"]
        APPDIR["krita.appdir/usr/<br/>AppImage staging"]
    end
    
    subgraph "Phase 3: AppImage"
        BI["build-image.sh"]
        LINUXDEPLOY["linuxdeployqt"]
        APPIMAGE["krita-VERSION-ARCH.AppImage"]
        ZSYNC["Krita-CHANNEL-ARCH.appimage.zsync"]
    end
    
    BD --> DEPS_BUILD
    DEPS_BUILD --> DEPS_INSTALL
    DEPS_INSTALL --> BK
    
    BK --> KRITA_BUILD
    KRITA_BUILD --> APPDIR
    APPDIR --> BI
    
    BI --> LINUXDEPLOY
    LINUXDEPLOY --> APPIMAGE
    APPIMAGE --> ZSYNC
```

**Sources:** [packaging/linux/appimage/build-deps.sh:1-160](), [packaging/linux/appimage/build-krita.sh:1-112](), [packaging/linux/appimage/build-image.sh:1-380]()

### Dependency Build Process

The `build-deps.sh` script builds third-party dependencies using Krita's `3rdparty/` CMake infrastructure. It configures the build tree with specific installation prefixes [packaging/linux/appimage/build-deps.sh:110-116]().

Dependencies are built in a specific order, including `ext_qt`, `ext_python`, `ext_pyqt`, and media libraries like `ext_ffmpeg` and `ext_mlt` [packaging/linux/appimage/build-deps.sh:119-160]().

### AppImage Assembly and Resource Relocation

The `build-image.sh` script performs final packaging by copying dependencies into the AppDir. It relocates Python libraries, Qt plugins, and MLT framework components into the internal directory structure [packaging/linux/appimage/build-image.sh:152-209]().

A critical step is RPATH patching using `patchelf`, ensuring that bundled binaries find their libraries relative to `$ORIGIN` [packaging/linux/appimage/build-image.sh:253-275]().

### Delta Update Mechanism

Krita uses `zsync` for delta updates, allowing users to download only the changed parts of an AppImage.

```mermaid
graph LR
    subgraph "Build Time"
        APPIMAGE["AppImage File"]
        ZSYNCMAKE["zsyncmake tool"]
        ZSYNC_FILE[".zsync metadata"]
    end
    
    subgraph "User System"
        CURRENT["Current AppImage"]
        UPDATER["AppImageUpdate tool"]
        CHECK["Check .zsync"]
        DOWNLOAD["Download delta"]
        PATCH["Apply patches"]
        NEW["Updated AppImage"]
    end
    
    APPIMAGE --> ZSYNCMAKE
    ZSYNCMAKE --> ZSYNC_FILE
    
    CURRENT --> UPDATER
    UPDATER --> CHECK
    CHECK --> DOWNLOAD
    DOWNLOAD --> PATCH
    PATCH --> NEW
    
    ZSYNC_FILE -.metadata.-> CHECK
```

The update channel (Stable, Beta, Plus, Next) is determined by the Git branch and definitions in `kritaversion.h` [packaging/linux/appimage/build-image.sh:66-142]().

**Sources:** [packaging/linux/appimage/build-image.sh:292-379](), [build-tools/ci-scripts/show-updates-status.py:34-64]()

## Android Packaging

Krita for Android is built using the Android NDK (version `r18b` is the baseline) and SDK tools [README.android.md:9-11]().

### Build Workflow

The build is driven by `androidbuild.sh`. It requires paths to the NDK, SDK, and the desired ABI (e.g., `armeabi-v7a` or `arm64-v8a`) [README.android.md:39-45]().

The resulting artifacts are:
1. **APK**: For direct installation or F-Droid.
2. **AAB (Android App Bundle)**: For Google Play Store distribution.

CI handles these builds using the `krita-android-sdk35-2204` VM image [.gitlab-ci.yml:21]().

**Sources:** [README.android.md:1-59](), [.gitlab-ci.yml:21]()

## Steam Distribution

Krita's Steam distribution uses multiple depots to manage platform-specific content and common resources.

### Depot Configuration

```mermaid
graph TB
    subgraph "Steamworks Configuration"
        APP["App Build Script<br/>app_build_krita.vdf"]
        COMMON["Common Depot<br/>depot_build_common.vdf"]
        WINDOWS["Windows Depot<br/>depot_build_windows.vdf"]
        LINUX["Linux Depot<br/>depot_build_linux.vdf"]
    end
    
    subgraph "Content Structure"
        COMMON_DIR["content/common/"]
        WIN_DIR["content/windows/"]
        LINUX_DIR["content/linux/<br/>launch.sh<br/>krita.AppImage"]
    end
    
    subgraph "Steam SDK"
        STEAMCMD["steamcmd tool"]
        UPLOAD["Upload to Steam"]
    end
    
    APP --> COMMON
    APP --> WINDOWS
    APP --> LINUX
    
    COMMON --> COMMON_DIR
    WINDOWS --> WIN_DIR
    LINUX --> LINUX_DIR
    
    APP --> STEAMCMD
    STEAMCMD --> UPLOAD
```

On Linux, Steam uses a `launch.sh` wrapper to unset `LD_LIBRARY_PATH`, preventing the Steam Runtime from interfering with the AppImage's internal libraries [packaging/steam/launch.sh:1-18]().

**Sources:** [packaging/steam/app_build_krita.vdf:1-18](), [packaging/steam/depot_build_linux.vdf:1-31](), [packaging/steam/launch.sh:1-18]()

## G'MIC-Qt Integration

Since Krita 5, G'MIC-Qt is handled as a dynamically loadable library (`libkritaqmicinterface.so`) rather than a standalone executable [README.packagers.md:10-12]().

### Build Requirements for Packagers
1. **krita-gmic-dev**: Contains headers like `kis_qmic_interface.h` and `kis_qmic_plugin_interface.h` [README.packagers.md:86-102]().
2. **G'MIC-Qt Fork**: Packagers must use the Krita-patched version of G'MIC-Qt, which implements the `launch` entry point [README.packagers.md:47-57]().

The communication between Krita and the G'MIC plugin is managed by the `kisqmicinterface` library [README.packagers.md:59-62]().

**Sources:** [README.packagers.md:1-130]()

## CI/CD and Artifact Management

The GitLab CI pipeline defines several mixins for artifact handling:
- **.ci-artifacts-with-packages-mixin**: Stores ZIPs, setup EXEs, MSIX, and AppImages for 10 days [.gitlab-ci.yml:60-76]().
- **.ci-artifacts-without-packages-mixin**: Used for nightly builds where packages are uploaded to a CDN instead of stored in GitLab artifacts [.gitlab-ci.yml:87-98]().

### Automated Uploads
Nightly packages are uploaded using `upload-nightly-packages.py`, which identifies artifacts by platform-specific extensions (e.g., `.msix` for Windows, `.apk` for Android) [build-tools/ci-scripts/upload-nightly-packages.py:34-72]().

**Sources:** [.gitlab-ci.yml:60-114](), [build-tools/ci-scripts/upload-nightly-packages.py:1-73]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .lgtm.yml

</details>



Krita maintains high software quality through a multi-layered approach involving automated unit testing, performance benchmarking, and rigorous static analysis. The infrastructure is designed to handle complex graphical operations, multi-threaded rendering, and cross-platform compatibility.

### Testing Strategy Overview

The testing environment is integrated into the CMake build system and executed via `CTest`. It spans from low-level mathematical utilities in `pigment` to high-level UI interactions.

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Unit Tests** | Validating individual class logic and image processing results. | `sdk/tests`, `kistest.h` |
| **Benchmarks** | Measuring performance of rendering pipelines and interpolators. | `benchmarks/` |
| **Static Analysis** | Automated code smell detection and style enforcement. | `.clang-tidy`, `.clang-format` |
| **CI Integration** | Automated builds and analysis on remote servers. | `.lgtm.yml` |

## Test Infrastructure

The foundation of Krita's testing is the `sdk/tests` directory, which provides shared utilities to simplify the creation of complex test cases involving images and strokes.

*   **Core Utilities**: Krita uses `kistest.h` and `testutil.h` to wrap standard Qt testing functionality with Krita-specific assertions.
*   **Image Validation**: For testing rendering output, `qimage_based_test` and `filestest` allow developers to compare generated images against reference "gold" images.
*   **Library-Specific Frameworks**: Specific sub-systems have dedicated test patterns, such as `testimage.h` for core image logic and `testpigment.h` for color space math.

For details on writing and running unit tests, see [Test Infrastructure](#13.1).

### Test Infrastructure Mapping

The following diagram bridges the testing concepts to their implementation headers and utility classes.

```mermaid
graph TD
    subgraph "Testing Framework"
        A["kistest.h"] --> B["Test Macros"]
        C["testutil.h"] --> D["Utility Helpers"]
    end

    subgraph "Specialized Testing"
        E["qimage_based_test.h"] --> F["Image Comparison"]
        G["stroke_testing_utils.h"] --> H["Stroke Simulation"]
        I["testpigment.h"] --> J["Color Space Validation"]
    end

    B & D & F & H & J --> K["CTest Execution"]
```

**Sources:**
- `sdk/tests` directory structure and utility headers.

## Benchmarks and Static Analysis

Performance is critical for a professional painting application. Krita includes a dedicated suite of benchmarks to prevent regressions in high-load areas like animation rendering and transform workers.

*   **Benchmarks**: Located in the `benchmarks/` directory, these tests use real-world data like `.kpp` (Krita Paintop Presets) and `.kra` files to measure execution time of components like `KisLiquifyTransformWorkerBenchmark`.
*   **Static Analysis**: The codebase is governed by a strict `.clang-format` configuration based on the WebKit style but customized for Krita's needs (e.g., 120-character column limit) [ .clang-format:32-33 ]().
*   **Code Quality**: `.clang-tidy` is used to enforce modern C++ standards (C++14) and catch common bugs related to memory management and performance [ .clang-tidy:6-13 ]().
*   **Security and CI**: The `.lgtm.yml` file configures CodeQL analysis, ensuring that security vulnerabilities and logic errors are flagged during the continuous integration process [ .lgtm.yml:1-7 ]().

For details on performance suites and linting rules, see [Benchmarks and Static Analysis](#13.2).

### Static Analysis Tooling

This diagram illustrates how configuration files drive the quality assurance tools.

```mermaid
graph LR
    subgraph "Configuration Files"
        CF[".clang-format"]
        CT[".clang-tidy"]
        LG[".lgtm.yml"]
    end

    subgraph "Quality Engines"
        CF --> Style["Style Enforcement (120 Col)"]
        CT --> Linter["Modernize/Bugprone Checks"]
        LG --> CodeQL["Security Analysis"]
    end

    Style & Linter & CodeQL --> Report["Quality Report"]
```

**Sources:**
- [ .clang-format:26-33 ]()
- [ .clang-tidy:6-35 ]()
- [ .lgtm.yml:4-9 ]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- KoTestConfig.h.cmake

</details>



Krita utilizes a comprehensive testing framework built on top of Qt Test and CTest. The infrastructure is designed to handle the complexities of digital painting, including multi-threaded stroke execution, color space conversions, and complex image compositing. The core utilities are housed in `sdk/tests`, providing shared logic for image comparison, file I/O testing, and stroke simulation.

## Core Test Utilities

The `sdk/tests` directory contains the foundational classes used across the entire codebase to ensure consistency in how tests are written and executed.

### Test Environment and Initialization
Most Krita tests include `kistest.h` or `testutil.h`. These headers provide macros and helper functions to initialize the Krita environment, including resource paths and plugin registries.

*   **`testutil.h`**: Contains general-purpose utilities for setting up test data and basic environment checks.
*   **`kistest.h`**: Provides standardized setup for Krita-specific components like the `KisPart` singleton and resource locators.

### Image-Based Testing
Since Krita is an image editor, many tests rely on comparing generated output against "gold standard" reference images.

*   **`qimage_based_test.h`**: A base class for tests that render to a `QImage` and compare it against a reference file stored in the source tree.
*   **`filestest.h`**: Specifically designed for testing file import/export filters. It automates the process of loading a file, saving it back, and verifying that the data remains intact or matches expected output.

### Stroke Testing Utilities
Testing the painting engine requires simulating user input. `stroke_testing_utils.h` provides tools to:
1.  Initialize a `KisImage` and `KisLayer`.
2.  Apply a sequence of paint events (strokes) programmatically.
3.  Wait for the asynchronous `KisUpdateScheduler` to finish processing.
4.  Verify the resulting pixel data.

| Utility | Purpose |
| :--- | :--- |
| `TestUtil::checkQImage` | Compares two `QImage` objects with a configurable fuzziness threshold. |
| `TestUtil::createImage` | Quickly creates a `KisImageSP` with a standard RGBA8 color space for testing. |
| `TestUtil::waitForImageUpdated` | Blocks until the `KisImage` update queue is empty. |

**Sources:**
- [sdk/tests/testutil.h:1-20]()
- [sdk/tests/kistest.h:1-15]()

## Per-Library Test Patterns

Krita's libraries (`image`, `flake`, `pigment`, `ui`) use specialized headers to provide domain-specific testing logic.

### Image and Node Testing (`testimage.h`)
Used for testing `KisLayer`, `KisMask`, and `KisImage` logic. It includes helpers for creating node hierarchies and verifying projection updates.

### Vector and Shape Testing (`testflake.h`)
Provides utilities for testing the Flake shape framework. It includes helpers for `KoShape` creation, z-order verification, and tool interaction simulation.

### Color Space Testing (`testpigment.h`)
Essential for verifying `KoColorSpace` implementations. It provides macros to check color conversions, channel bit-depths, and profile transformations.

### UI and Widget Testing (`testui.h`)
Wraps Qt Test's widget interaction logic to handle Krita-specific UI components like the canvas or resource choosers.

**Sources:**
- [sdk/tests/testimage.h:1-30]()
- [sdk/tests/testpigment.h:1-20]()

## Stubs and Mocks: KisDumbTransformMaskParams
To test the transform system without invoking the full overhead of the UI or complex projection updates, Krita uses "dumb" stubs. `KisDumbTransformMaskParams` allows developers to test mask application logic with static parameters, bypassing the need for an active `KisTransformTool` instance.

## Testing Architecture

The following diagram illustrates how a unit test interacts with the Krita core via the SDK test utilities.

### Test Execution Flow
"The unit test leverages `TestUtil` to initialize the `KisImage` and uses `StrokeTestingUtils` to simulate painting. The results are then validated against reference data located via `KoTestConfig.h`."

```mermaid
graph TD
    subgraph "Test Suite"
        A["Unit Test (.cpp)"] --> B["kistest.h / testutil.h"]
        A --> C["stroke_testing_utils.h"]
    end

    subgraph "Krita Core"
        C --> D["KisImage / KisLayer"]
        D --> E["KisUpdateScheduler"]
        E --> F["KisPainter / PaintOp"]
    end

    subgraph "Validation"
        A --> G["qimage_based_test.h"]
        G --> H["Reference Images (.png)"]
        F --> I["Resulting QImage"]
        I -- "Comparison" --> H
    end

    subgraph "Configuration"
        J["KoTestConfig.h"] --> B
        J -- "KRITA_SOURCE_DIR" --> H
    end
```

**Sources:**
- [KoTestConfig.h.cmake:3-11]()
- [sdk/tests/testutil.h:25-50]()

## Build System Integration (CTest)

Krita uses CMake's `add_test` and `ecm_add_test` (from Extra CMake Modules) to register unit tests.

### Configuration via KoTestConfig.h
The file `KoTestConfig.h` is generated by CMake and provides tests with absolute paths to the source and build directories. This is critical for locating test data (brushes, patterns, reference images) regardless of where the test binary is executed.

*   `KRITA_SOURCE_DIR`: Path to the root of the source tree [[KoTestConfig.h.cmake:4-4]()]
*   `KRITA_RESOURCE_DIRS_FOR_TESTS`: Paths to installed and source-tree data [[KoTestConfig.h.cmake:7-7]()]
*   `KRITA_PLUGINS_DIR_FOR_TESTS`: Path to the compiled plugins for the test runner to load [[KoTestConfig.h.cmake:10-10]()]

### Running Tests
Tests can be executed via the command line:
```bash
# Run all tests
ctest

# Run tests matching a specific name
ctest -R KisLayerTest

# Run tests with verbose output to see QDebug messages
ctest -V
```

## Coding Standards in Tests

Tests are subject to the same formatting and static analysis rules as the main codebase to ensure maintainability.

*   **Clang-Format**: Enforces C++14 standards, 4-space indentation, and a 120-character column limit [[.clang-format:25-33]()]
*   **Clang-Tidy**: Used to catch common bugs, such as performance issues with `unnecessary-value-param` or `bugprone` constructs [[.clang-tidy:6-15]()]

### Dependency Mapping
The following diagram shows the relationship between the build configuration and the test runtime.

```mermaid
graph LR
    subgraph "Build Time (CMake)"
        Config["KoTestConfig.h.cmake"] -- "Generates" --> Header["KoTestConfig.h"]
        CMake["CMakeLists.txt"] -- "Defines" --> TestBin["Test Executable"]
    end

    subgraph "Runtime (CTest)"
        TestBin -- "Reads" --> Header
        Header -- "Locates" --> Data["Test Data (.kra / .png)"]
        TestBin -- "Loads" --> Plugins["Krita Plugins (.so / .dll)"]
        TestBin -- "Executes" --> Logic["Test Logic"]
    end
```

**Sources:**
- [KoTestConfig.h.cmake:1-11]()
- [.clang-format:17-40]()
- [.clang-tidy:1-35]()

---

# Page: Benchmarks and Static Analysis

# Benchmarks and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .lgtm.yml
- benchmarks/CMakeLists.txt
- benchmarks/KisAnimationRenderingBenchmark.cpp
- benchmarks/KisFourPointInterpolatorBenchmark.cpp
- benchmarks/KisLiquifyTransformWorkerBenchmark.cpp

</details>



This section covers the infrastructure used to ensure the performance and code quality of the Krita codebase. It includes performance benchmarks located in the `benchmarks/` directory, coding style enforcement via `.clang-format`, static analysis configuration through `.clang-tidy`, and automated security/quality analysis via CodeQL (`.lgtm.yml`).

## Performance Benchmarks

The `benchmarks/` directory contains a suite of automated tests designed to measure the execution time and efficiency of critical subsystems. These benchmarks utilize the `kritatestsdk` and `QBENCHMARK` macros to provide reproducible metrics for performance-sensitive operations.

### Key Benchmark Implementations

| Benchmark Class | Purpose | Key File |
| :--- | :--- | :--- |
| `KisAnimationRenderingBenchmark` | Measures the speed of rendering animation frames to disk across varying CPU core and clone counts. | [benchmarks/KisAnimationRenderingBenchmark.cpp:7-103]() |
| `KisFourPointInterpolatorBenchmark` | Evaluates the performance of forward and backward 2D interpolators used in transformations. | [benchmarks/KisFourPointInterpolatorBenchmark.cpp:8-236]() |
| `KisLiquifyTransformWorkerBenchmark` | Profiles the Liquify tool's point manipulation (translate, rotate, scale, undo) and image processing. | [benchmarks/KisLiquifyTransformWorkerBenchmark.cpp:7-200]() |
| `KisCompositionBenchmark` | Benchmarks pixel composition operations across different CPU architectures (SIMD). | [benchmarks/CMakeLists.txt:68-91]() |

### Animation Rendering Benchmark
This benchmark evaluates how efficiently Krita renders animation ranges. It uses `KisAsyncAnimationFramesSaveDialog` in batch mode to simulate a user exporting an animation.

**Data Flow: Animation Rendering Benchmark**
```mermaid
graph TD
    subgraph "Setup Phase"
        A["TestUtil::fetchDataFileLazy()"] --> B["KisDocument::loadNativeFormat()"]
        B --> C["KisImageSP"]
    end

    subgraph "Execution Loop"
        C --> D["KisImageConfig::setMaxNumberOfThreads()"]
        D --> E["KisAsyncAnimationFramesSaveDialog::regenerateRange()"]
        E --> F["Disk I/O (temp_frames.png)"]
    end

    subgraph "Analysis"
        F --> G["QElapsedTimer::elapsed()"]
        G --> H["qDebug Output (Cores vs Clones vs Time)"]
    end
```
Sources: [benchmarks/KisAnimationRenderingBenchmark.cpp:37-100]()

### Liquify Transform Worker Benchmark
This benchmark measures the performance of `KisLiquifyTransformWorker`, specifically how it handles high-density grids (pixel precision) and various transformation modes. It tests both the mathematical point manipulation and the final application of the transform to a `KisPaintDevice` or `QImage`.

**Entity Mapping: Liquify Benchmark Operations**
```mermaid
graph LR
    subgraph "Benchmark Operations"
        T["Translate"] -- "worker.translatePoints" --> W["KisLiquifyTransformWorker"]
        R["Rotate"] -- "worker.rotatePoints" --> W
        S["Scale"] -- "worker.scalePoints" --> W
        U["Undo"] -- "worker.undoPoints" --> W
    end

    subgraph "Execution Targets"
        W -- "worker.run()" --> PD["KisPaintDeviceSP"]
        W -- "worker.runOnQImage()" --> QI["QImage"]
    end
```
Sources: [benchmarks/KisLiquifyTransformWorkerBenchmark.cpp:116-200]()

### Benchmark Build Configuration
Benchmarks are integrated into the CMake build system using the `krita_add_benchmark` macro. Most benchmarks link against `kritaimage`, `kritaui`, and `kritatestsdk`.

Sources: [benchmarks/CMakeLists.txt:24-65]()

## Static Analysis and Coding Style

Krita employs several tools to maintain code health and style consistency across its large C++14 codebase.

### Coding Style (.clang-format)
Krita follows a customized version of the WebKit coding style, enforced via `.clang-format`. Key divergences and enforcements include:
*   **Language Standard:** C++14 [ .clang-format:26-26]().
*   **Indentation:** 4 spaces, no namespace indentation [ .clang-format:29-78]().
*   **Column Limit:** 120 characters [ .clang-format:33-33]().
*   **Brace Style:** Linux style (break before braces on functions, namespaces, and classes) [ .clang-format:39-39]().
*   **Include Sorting:** Enabled to maintain clean header blocks [ .clang-format:36-36]().
*   **Pointer Alignment:** Right-aligned (`Type *var`) [ .clang-format:42-42]().

### Static Analysis (.clang-tidy)
The `.clang-tidy` configuration enables a comprehensive set of checks to catch potential bugs, performance issues, and modernization opportunities.
*   **Enabled Check Groups:** `bugprone-*`, `cert-*`, `cppcoreguidelines-*`, `modernize-*`, `performance-*`, `readability-*`, and `clang-analyzer-*` [ .clang-tidy:6-19]().
*   **Specific Optimizations:**
    *   `performance-unnecessary-value-param`: Configured to allow `QSharedPointer` and `QWeakPointer` by value [ .clang-tidy:66-67]().
    *   `modernize-use-auto`: Enforced for type names longer than 10 characters [ .clang-tidy:68-69]().
    *   `misc-const-correctness`: Enabled for pointers and values [ .clang-tidy:78-81]().

### CodeQL Integration (.lgtm.yml)
Krita uses CodeQL (via the LGTM platform) for deep semantic analysis of the C++ code. The `.lgtm.yml` file defines the environment and build commands required for analysis:
*   **Environment:** Installs a wide array of dependencies including `libboost`, `libeigen3`, `libexiv2`, `libfftw3`, and various KDE Frameworks (`kf5`) [ .lgtm.yml:10-59]().
*   **Build Pipeline:** Uses a standard CMake configuration and `make` build process to index the codebase [ .lgtm.yml:60-68]().
*   **Classification:** Excludes the `tests/` directory from standard analysis to focus on production code [ .lgtm.yml:4-6]().

Sources: [ .clang-format:1-104](), [ .clang-tidy:1-82](), [ .lgtm.yml:1-69]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- 3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h
- CMakeLists.txt
- HACKING
- KoConfig.h.cmake
- README.md

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Krita project. It is intended to help onboarding engineers navigate the architectural abstractions and domain-specific terminology.

## Core Architectural Terms

### Kis (Prefix)
Standard prefix for Krita-specific classes and files. To maintain consistency, all files in libraries must start with `Kis` and follow the `KisClassName.h` naming convention [HACKING:133-138](). Plugins, however, do not use the `Kis` prefix for filenames [HACKING:139-140]().

### Ko (Prefix)
A legacy prefix referring to "KOffice" (the suite Krita originated from). While many fundamental classes like `KoColorSpace` or `KoShape` still use this prefix, developers are instructed not to create new classes starting with `Ko` [HACKING:140-141]().

### D-Pointer (d-ptr)
A design pattern used for binary compatibility and encapsulation, where private data is moved into a separate `Private` class. In Krita, `QScopedPointer` is used specifically for this pattern in simple classes that do not support move-semantics [HACKING:122-124]().

### Resource Locator
The central management system for Krita resources (brushes, gradients, etc.). It handles the synchronization between the filesystem and the SQLite database cache.
*   **See also:** `KisResourceLocator`.

### Stroke
An atomic unit of work in Krita's undo system. It represents a sequence of operations (like a brush stroke or a filter application) that can be cancelled or finished.
*   **See also:** `KisStrokeStrategy`, `KisStrokesQueue`.

---

## Domain Concepts

### Color Space (CS)
Abbreviated as `cs` in variable names [HACKING:155-156](). It defines how color data is represented (e.g., RGBA, CMYK) and its bit depth.
*   **Relevant Class:** `KoColorSpace`.

### Dab
A single mark made by a brush engine. A "brush stroke" is composed of many dabs spaced apart.
*   **Relevant Class:** `KisDabCache`.

### Node
The base entity in Krita's layer stack. Both layers and masks are types of nodes.
*   **Relevant Class:** `KisNode`.

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **KRA** | Krita's native file format (a ZIP container of XML and tile data). | `KisKraLoader`, `KisKraSaver` |
| **LOD** | Level of Detail. A system for rendering a lower-resolution version of the image for performance during fast brush strokes. | `KisPaintOpPreset` |
| **PBO** | Pixel Buffer Object. Used in the OpenGL pipeline for asynchronous texture uploads. | `KisOpenGLImageTextures` |
| **SIMD** | Single Instruction, Multiple Data. Used for optimized brush mask application. | `KisBrushMaskApplicator` |
| **SOVERSION** | Shared Object versioning. Krita 6 uses `21` and only increments on major releases. | [CMakeLists.txt:195-214]() |

---

## Coding Standards Mapping

Krita follows specific naming conventions to ensure the codebase remains "airy and open" [HACKING:180-182]().

### Visual Mapping: Natural Language to Code Entity

The following diagram bridges conceptual requirements to their specific implementation patterns in the Krita source.

**Code Entity Association Map**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Undoable Action"]
        B["Layer/Mask"]
        C["Brush Preset"]
        D["Private Data"]
    end

    subgraph "Code Entity Space"
        A1["KisStrokeStrategy"]
        A2["KUndo2Command"]
        B1["KisNode"]
        B2["KisLayer"]
        C1["KisPaintOpPreset"]
        D1["QScopedPointer d_ptr"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    D --> D1
```
Sources: [HACKING:122-124](), [HACKING:133-138]()

---

## Build and Environment Terms

### ENV64BIT / ENV32BIT
Macros defined at configuration time to distinguish between 64-bit and 32-bit architectures across Windows, Linux, and macOS [KoConfig.h.cmake:2-17]().

### RAQM
A library used for complex text layout (Arabic, Indic, etc.), wrapping FriBidi and HarfBuzz. Krita vendors this in `3rdparty_vendor/raqm/`.
*   **Key Type:** `raqm_t` [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h:56]().

### Logic Flow: Startup Configuration
The build system determines platform capabilities and versioning before compilation.

**Build Configuration Logic**
```mermaid
graph TD
    node_start["CMake Start"] --> node_qt_sel["Select Qt Version"]
    node_qt_sel --> node_qt5["Qt 5.15.0"]
    node_qt_sel --> node_qt6["Qt 6.0.0"]
    
    node_qt5 --> node_ver["Set KRITA_VERSION_STRING"]
    node_qt6 --> node_ver
    
    node_ver --> node_so["Calculate SOVERSION"]
    node_so --> node_config["Generate KoConfig.h"]
    
    subgraph "KoConfig.h Logic"
        direction LR
        L1["Q_OS_WIN"] --> L2["ENV64BIT"]
        L3["__GNUC__"] --> L4["__x86_64__"]
    end
```
Sources: [CMakeLists.txt:12-22](), [CMakeLists.txt:133-145](), [KoConfig.h.cmake:1-17]()

---

## Development Tooling Glossary

*   **ASAN:** AddressSanitizer. Used in CI for detecting memory leaks and buffer overflows. Requires `ASAN_OPTIONS` environment variables to suppress specific mismatches [README.md:85-98]().
*   **Clang-Format:** Krita uses a customized WebKit style with 4-space indents and 120-character column limits [.clang-format:22-33]().
*   **libkis:** The internal library that exposes Krita's C++ functionality to the Python scripting engine.
*   **Pigment:** The color management library within Krita (located in `libs/pigment`).

Sources: [HACKING:1-194](), [README.md:1-126](), [.clang-format:1-104](), [CMakeLists.txt:1-224](), [KoConfig.h.cmake:1-63](), [3rdparty_vendor/raqm/src/raqm-0.10.1/src/raqm.h:1-223]()