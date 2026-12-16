# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- CMakeLists.txt
- README.md
- TODO.txt
- TS/docs/donations.html
- TS/readme.html
- platform/osx/Info.plist
- src/document.h
- src/main.cpp
- src/system.h

</details>



## Purpose and Scope

This page provides a high-level introduction to the TreeSheets codebase architecture, explaining the purpose of the application, its core design principles, and how the major subsystems fit together. For detailed information about specific subsystems, see:
- Core architectural components: **Core Architecture**
- Data model and rendering: **Data Model and Rendering**
- User interface implementation: **User Interface**
- Build system details: **Build System and Development**

## What TreeSheets Is

TreeSheets is a free-form hierarchical data organizer implemented in C++ using the wxWidgets cross-platform GUI framework [README.md:9-17](). It provides spreadsheet-like editing capabilities with unlimited hierarchical nesting, allowing users to organize complex information structures like todo lists, project plans, outlines, and databases [README.md:13-16]().

The application stores data in a native `.cts` binary format, identified by the "TSFF" magic header [src/document.h:168-169](). It supports import/export to multiple formats including CSV, XML, HTML, and PNG images [src/main.cpp:51-60](). It supports Windows, macOS, and Linux platforms, with automated builds for x64 and ARM64 architectures [.github/workflows/build.yml:12-91]().

**Sources:** [README.md:1-17](), [CMakeLists.txt:14-17](), [src/main.cpp:51-60](), [.github/workflows/build.yml:12-91](), [src/document.h:168-169]()

## Application Architecture

TreeSheets follows a layered architecture with clear separation between the GUI framework, document model, and rendering pipeline. The codebase is designed to be "dense and terse," prioritizing simplicity and performance over complex abstractions [README.md:43-48]().

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual application components to their specific class implementations in the codebase.

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        App["Application Instance"]
        Win["Main Window"]
        View["Drawing Surface"]
        State["Global State"]
        Doc["Active Document"]
        Node["Data Node"]
        GridObj["2D Container"]
        ScriptVM["Scripting Engine"]
    end

    subgraph "Code Entity Space"
        TSApp["TSApp"]
        TSFrame["TSFrame"]
        TSCanvas["TSCanvas"]
        System["System (Singleton)"]
        Document["Document"]
        Cell["Cell"]
        Grid["Grid"]
        Lobster["Lobster VM"]
    end

    App -.-> TSApp
    Win -.-> TSFrame
    View -.-> TSCanvas
    State -.-> System
    Doc -.-> Document
    Node -.-> Cell
    GridObj -.-> Grid
    ScriptVM -.-> Lobster

    TSApp -->|"creates"| System
    TSApp -->|"manages"| TSFrame
    TSFrame -->|"contains"| TSCanvas
    TSCanvas -->|"references"| Document
    Document -->|"owns root"| Cell
    Cell -->|"may own"| Grid
    Grid -->|"contains many"| Cell
    System -->|"owns"| Lobster
```

**Sources:** [src/system.h:1-2]() [src/document.h:11-13]() [src/main.cpp:253-256]() [CMakeLists.txt:91-104]()

## Core Components

### Application Layer

The application layer leverages wxWidgets to provide a cross-platform desktop experience. It manages the lifecycle of the program and user interaction.

| Component | Purpose |
|-----------|---------|
| `TSApp` | Entry point that handles initialization and event loop setup. |
| `TSFrame` | Main window class that manages the `wxAuiNotebook` and overall frame state [src/system.h:2, 139](). |
| `TSCanvas` | The drawing surface for a document, handling mouse and keyboard events [src/document.h:12](). |
| `System` | Global singleton managing shared resources like the image list, configuration via `wxConfigBase`, and scripting [src/system.h:1-18](). |

**Sources:** [src/system.h:1-18](), [src/document.h:11-13](), [CMakeLists.txt:123-183]()

### Document Model

The core data structure is a recursive tree where each `Cell` can contain both text and a `Grid`, and each `Grid` contains an array of `Cell` objects.

| Component | Key Responsibilities |
|-----------|---------------------|
| `Document` | Manages the root cell, selection state, and undo/redo history [src/document.h:11-33](). |
| `Cell` | Hierarchy node with text content and an optional grid pointer. Supports types like `CT_DATA` and `CT_CODE` [src/system.h:175-177](). |
| `Grid` | 2D container representing a tabular layout within a cell [src/system.h:177](). |
| `Selection` | Tracks current user focus and range within the document hierarchy [src/document.h:14-17](). |

**Sources:** [src/document.h:1-33](), [src/system.h:175-182]()

## Key Data Structures

### Cell-Grid Hierarchy

The fundamental data structure is defined by mutual recursion between `Cell` and `Grid`. Cells contain layout and styling metadata, including color constants like `g_cellcolor_default` (0xFFFFFF) and `g_textcolor_default` (0x000000) [src/main.cpp:20-21]().

- **Cell**: Contains text and an optional grid. It supports various types such as `CT_DATA`, `CT_CODE`, `CT_VARD`, and `CT_VARU` [src/main.cpp:47-99]().
- **Grid**: A container representing a 2D layout. It handles margins via `g_grid_margin` and `g_cell_margin` [src/main.cpp:4-5]().

### UI and Event Handling

TreeSheets uses an action ID system (A_*) to map user inputs to document operations [src/main.cpp:41-265]().

**Diagram: Event Dispatch Flow**
```mermaid
graph TD
    Input["User Input (Mouse/Keyboard)"]
    Canvas["TSCanvas (wxScrolledWindow)"]
    Frame["TSFrame (wxFrame)"]
    Action["Action ID (e.g., A_SAVEALL)"]

    Input --> Canvas
    Input --> Frame
    Canvas -->|"Mouse/Keyboard Events"| Canvas
    Frame -->|"Menu Events"| Frame
    Frame -->|"Dispatch Action"| Action
    Action -->|"Document Mutation"| Document["Document / Cell"]
```

**Sources:** [src/main.cpp:41-265](), [src/document.h:11-12]()

## Program Flow

### Startup Sequence

The application initializes the global `System` environment before creating the main UI frame. The version is tracked by `TS_VERSION` (currently 25) [src/main.cpp:3]().

**Diagram: Bootstrapping Sequence**
```mermaid
sequenceDiagram
    participant App as TSApp
    participant Sys as System
    participant Frame as TSFrame
    
    App->>App: OnInit()
    App->>Sys: new System(portable)
    Sys->>Sys: Load Config (wxConfigBase)
    App->>Frame: Create Main Window
    Sys->>Sys: Init(filename)
    Sys->>Sys: LoadDB() or LoadTutorial()
```

**Sources:** [src/main.cpp:3](), [src/system.h:65-108, 124-148]()

## Persistence and File Format

Documents are saved in a custom binary format using `wxDataOutputStream` and `wxZlibOutputStream` [src/document.h:167, 188]().

1. **Header**: Magic string "TSFF" and version `TS_VERSION` (v25) [src/document.h:168-169]().
2. **Images**: All referenced images in `sys->imagelist` are saved if their reference count (`trefc`) is greater than zero [src/document.h:176-185](). Supported types include PNG ('I') and JPEG ('J') [src/main.cpp:32-33]().
3. **Compression**: The cell tree is serialized using zlib-backed streams at compression level 9 [src/document.h:188-191]().

**Sources:** [src/document.h:136-197](), [src/main.cpp:3-33](), [src/system.h:18]()

## Build System and Dependencies

TreeSheets uses CMake (minimum version 3.25) for cross-platform builds and manages dependencies via `FetchContent` [CMakeLists.txt:1-69]().

| Dependency | Version | Purpose |
|------------|---------|---------|
| **wxWidgets** | v3.3.3 | Core GUI framework including `aui`, `adv`, `core`, `xml`, and `net` modules [CMakeLists.txt:73-77, 183](). |
| **Lobster** | v2026.4 | Scripting engine integration (optional via `ENABLE_LOBSTER`) [CMakeLists.txt:82-86, 91-121](). |

The build system supports interprocedural optimization (IPO/LTO) and static linking of runtimes on Windows [CMakeLists.txt:24-44](). Continuous Integration is handled via GitHub Actions for Linux, Windows (including ARM64 via `windows-11-vs2026-arm`), and macOS [.github/workflows/build.yml:1-169]().

**Sources:** [CMakeLists.txt:1-183](), [.github/workflows/build.yml:1-169]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/main.cpp
- src/stdafx.h
- src/system.h
- src/threadpool.h
- src/tools.h

</details>



## Purpose and Scope

This document describes the fundamental architectural components that form the backbone of TreeSheets. It covers the application entry point, the `System` singleton, the `Document` structure, and their relationships. For details about specific subsystems, see:

- [Application Lifecycle](#2.1) — Document the application startup, initialization, and shutdown processes including `TSApp` entry point and event loop setup.
- [Document Management](#2.2) — Explain the `Document` class, document lifecycle (create, load, save, close), file operations, and autosave functionality.
- [System State Management](#2.3) — Document the `System` singleton, global application services, shared resources (imagelist, config, evaluator), and multi-document coordination.
- [Utility Layer](#2.4) — Document the foundational utilities including precompiled headers (`stdafx.h`), helper functions (`tools.h`), thread pool, cross-platform abstractions, and the StackWalker crash-reporting library.

## Architectural Overview

TreeSheets follows a layered architecture with clear separation between application control, global services, UI presentation, and data management. The architecture is organized around three core components:

1.  **`TSApp`** - Application entry point and lifecycle manager.
2.  **`System`** - Global singleton providing shared services [src/system.h:1-2]().
3.  **`Document`** - Document state and operations container [src/document.h:11-13]().

The application uses wxWidgets for cross-platform UI support [src/stdafx.h:9-23](), with a Model-View-Controller-like separation where `Document` objects represent data/logic, `TSCanvas` handles rendering, and `TSFrame` manages the window and user interactions.

**Key Architectural Characteristics:**

| Aspect | Implementation |
| :--- | :--- |
| UI Framework | wxWidgets 3.3.3 [src/stdafx.h:9-23]() |
| State Management | `System` singleton pattern (accessed via global `sys`) [src/system.h:1]() |
| Multi-Document | `wxAuiNotebook` managed via `TSFrame` [src/system.h:139-144]() |
| File Format | Binary `.cts` (TSFF) version 25 with zlib compression [src/main.cpp:3](), [src/document.h:168-190]() |
| Undo/Redo | Per-document stack with cell cloning [src/document.h:32-33]() |

## Component Hierarchy

This diagram bridges the conceptual "System" with the concrete classes found in the codebase.

```mermaid
graph TD
    TSApp["TSApp<br/>(wxApp)"]
    System["System<br/>(treesheets::sys)"]
    TSFrame["TSFrame<br/>(wxFrame)"]
    Notebook["wxAuiNotebook<br/>(frame->notebook)"]
    TSCanvas1["TSCanvas<br/>(wxScrolledWindow)"]
    Doc1["Document<br/>(canvas->doc)"]
    Root1["Cell<br/>(doc->root)"]
    Grid1["Grid<br/>(root->grid)"]
    
    TSApp -->|"initializes"| System
    System -->|"owns"| TSFrame
    TSFrame -->|"contains"| Notebook
    Notebook -->|"manages pages"| TSCanvas1
    TSCanvas1 -->|"owns"| Doc1
    Doc1 -->|"owns"| Root1
    Root1 -->|"contains"| Grid1
    
    System -.->|"global access"| Doc1
```

**Sources:**
- [src/system.h:1-2]()
- [src/system.h:118-122]()
- [src/document.h:11-13]()

## Application Entry Point

The `TSApp` class (derived from `wxApp`) serves as the application entry point. It handles initialization and event loop management.

```mermaid
sequenceDiagram
    participant Main as TSApp::OnInit
    participant TSApp as TSApp : wxApp
    participant System as System : sys
    participant TSFrame as TSFrame : frame
    
    Main->>TSApp: OnInit()
    TSApp->>System: new System(portable)
    TSApp->>TSFrame: new TSFrame(this)
    TSApp->>System: Init(filename)
    System->>System: LoadDB(filename)
    System->>TSFrame: NewTab(doc)
```

**Key Responsibilities:**

| Responsibility | Implementation |
| :--- | :--- |
| Configuration | `wxConfigBase` for portable/registry settings [src/system.h:13]() |
| Initial Loading | `System::Init` handles session restoration [src/system.h:124-148]() |
| Global Timer | `every_second_timer` triggers autosaves and config flushes [src/system.h:52-57]() |

For details, see [Application Lifecycle](#2.1).

**Sources:**
- [src/system.h:65-108]()
- [src/system.h:124-148]()

## System State Management

The `System` class is a global singleton that provides shared services and resources. It coordinates between multiple documents and manages application-wide settings.

```mermaid
graph TB
    subgraph "System Singleton [src/system.h]"
        sys["System"]
        cfg["unique_ptr&lt;wxConfigBase&gt; cfg"]
        eval["Evaluator evaluator"]
        imgs["vector&lt;unique_ptr&lt;Image&gt;&gt; imagelist"]
        clip["unique_ptr&lt;Cell&gt; cellclipboard"]
        timer["TimerStruct every_second_timer"]
    end
    
    sys --> cfg
    sys --> eval
    sys --> imgs
    sys --> clip
    sys --> timer
```

**Core Services Provided:**

| Service | Member | Purpose |
| :--- | :--- | :--- |
| Configuration | `cfg` | Persistent settings storage [src/system.h:13]() |
| Formula Evaluation | `evaluator` | Expression and operation engine [src/system.h:15]() |
| Image Management | `imagelist` | Shared image deduplication and storage [src/system.h:18]() |
| Clipboard | `cellclipboard` | Cell copy/paste buffer [src/system.h:17]() |
| Global Timer | `every_second_timer` | Periodic state flushing every 1000ms [src/system.h:52-57, 147]() |

For details, see [System State Management](#2.3).

**Sources:**
- [src/system.h:1-63]()
- [src/system.h:65-108]()

## Document Management

The `Document` class represents a single TreeSheets document (`.cts`). It manages the recursive `Cell` tree, undo history, and rendering context [src/document.h:11-13]().

**Key Document Members:**

| Member | Type | Purpose |
| :--- | :--- | :--- |
| `root` | `unique_ptr<Cell>` | Root of the cell tree hierarchy [src/document.h:13]() |
| `selected` | `Selection` | Current selection state [src/document.h:16]() |
| `undolist` | `vector<unique_ptr<UndoItem>>` | Undo stack of snapshots [src/document.h:32]() |
| `filename` | `wxString` | Path to `.cts` file [src/document.h:36]() |
| `modified` | `bool` | Dirty flag for unsaved changes [src/document.h:40]() |

**Document Operations:**

- **Persistence**: `SaveDB()` serializes the document to the native `TSFF` binary format using `wxZlibOutputStream` with compression level 9 [src/document.h:136-197]().
- **Undo/Redo**: Uses `UndoItem` structures to store snapshots of the cell hierarchy, including the selection path [src/document.h:1-9]().
- **Tab Management**: New documents are integrated into the UI via `System::NewTabDoc` [src/system.h:118-122]().

For details, see [Document Management](#2.2).

**Sources:**
- [src/document.h:1-46]()
- [src/document.h:136-197]()
- [src/system.h:118-122]()

## Utility Layer

The utility layer provides foundational support across the codebase, including memory helpers and threading.

- **Precompiled Headers**: `stdafx.h` centralizes wxWidgets, STL, and core utility includes like `tools.h` and `threadpool.h` [src/stdafx.h:1-90]().
- **Core Constants**: `main.cpp` defines essential application constants like versioning (`TS_VERSION = 25`) and default colors [src/main.cpp:3-30]().
- **Action IDs**: A comprehensive `enum` defines all command identifiers (e.g., `A_SAVEALL`, `A_ZOOMIN`) for the menu and event system [src/main.cpp:41-264]().
- **Helper Macros**: `tools.h` provides essential macros for iteration (`loopv`, `loopvrev`) and platform abstractions like `PATH_SEPARATOR` [src/tools.h:12-57]().
- **Concurrency**: `ThreadPool` provides a worker-thread queue for asynchronous tasks [src/threadpool.h:1-53]().

For details, see [Utility Layer](#2.4).

**Sources:**
- [src/main.cpp:1-264]()
- [src/stdafx.h:1-93]()
- [src/tools.h:1-95]()
- [src/threadpool.h:1-53]()

## Memory Management

TreeSheets employs a modern C++ ownership strategy to manage its hierarchical data:

- **Ownership**: The `Document` owns the `root` cell via `unique_ptr<Cell>` [src/document.h:13](). This ensures recursive deletion of the entire `Grid` and `Cell` tree when a document is closed.
- **Smart Pointers**: `unique_ptr` is used extensively for system components like `cfg` [src/system.h:13](), `cellclipboard` [src/system.h:17](), and undo history items [src/document.h:32]().
- **Image Resources**: The `imagelist` stores images in `unique_ptr<Image>` wrappers [src/system.h:18](). Reference counting is used during serialization to identify which images need to be saved [src/document.h:174-185]().

**Sources:**
- [src/document.h:13]()
- [src/document.h:32-33]()
- [src/system.h:13-18]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This document details the initialization, startup, and shutdown sequences of the TreeSheets application. It covers the entry point via `TSApp`, command-line argument parsing, single-instance enforcement using Inter-Process Communication (IPC), platform-specific initialization (HiDPI, paths), and the transition into the main event loop.

---

## Application Entry Point

TreeSheets is built on the wxWidgets framework. The main application class is `TSApp`, which inherits from `wxApp` [src/tsapp.h:9-10](). The application execution starts via the `IMPLEMENT_APP` macro (standard wxWidgets entry point).

The primary initialization logic resides in `TSApp::OnInit()` [src/tsapp.h:25-104](), which is called by the framework before the main event loop begins.

| Component | File | Description |
|-----------|------|-------------|
| `TSApp` | [src/tsapp.h:9-23]() | Main application class managing the frame, IPC server, and instance checking. |
| `OnInit` | [src/tsapp.h:25-104]() | Virtual override for application-level initialization. |
| `OnExit` | [src/tsapp.h:127-130]() | Virtual override for application-level cleanup. |

**Sources:** [src/tsapp.h:9-130]()

---

## Initialization Sequence Diagram

The following diagram illustrates the flow from the operating system entry point to the document being ready for user interaction.

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant wx as "wxWidgets Framework"
    participant TSApp as "TSApp (wxApp)"
    participant Checker as "wxSingleInstanceChecker"
    participant Sys as "System (Singleton)"
    participant Frame as "TSFrame (wxFrame)"
    participant Script as "Lobster VM"

    OS->>wx: Execute Binary
    wx->>TSApp: "OnInit()"
    
    TSApp->>TSApp: "wxStandardPaths::GetExecutablePath()"
    Note right of TSApp: Parse flags: -p, -i, -m, -d
    
    TSApp->>Checker: "instance_checker.reset()"
    Checker-->>TSApp: "IsAnotherRunning()?"
    
    alt Another Instance Running
        TSApp->>wx: "wxClient::MakeConnection()"
        Note over TSApp: Send filename via IPC
        TSApp-->>wx: "return false" (Exit)
    else First Instance
        TSApp->>Sys: "make_unique<System>(portable)"
        TSApp->>Sys: "sys->UpdatePens()"
        TSApp->>TSApp: "SetupInternationalization()"
        TSApp->>Frame: "new TSFrame(this)"
        
        opt ENABLE_LOBSTER
            TSApp->>Script: "ScriptInit(GetDataPath(\"scripts/\"))"
        end
        
        TSApp->>TSApp: "serv->Create(service)"
        TSApp-->>wx: "return true"
    end
    
    wx->>TSApp: "OnEventLoopEnter()"
    TSApp->>Frame: "frame->AppOnEventLoopEnter()"
    TSApp->>Sys: "sys->Init(filename)"
```

**Sources:** [src/tsapp.h:25-111](), [src/tsapp.h:76-77](), [src/tsframe.h:30-34]()

---

## Command-Line Argument Processing

The application processes arguments in a loop within `OnInit()` [src/tsapp.h:44-58]().

| Flag | Action | Code Reference |
|------|--------|----------------|
| `-p` | **Portable Mode**: Forces the use of local configuration files. | [src/tsapp.h:47]() |
| `-i` | **Multi-Instance**: Disables the `wxSingleInstanceChecker`. | [src/tsapp.h:48]() |
| `-m` | **Minimized**: Sets `sys->startminimized` to true. | [src/tsapp.h:49](), [src/tsapp.h:78]() |
| `-d` | **Dump Builtins**: Triggers `TSDumpBuiltinDoc()` and exits. Used for script documentation. | [src/tsapp.h:50-54](), [src/tsapp.h:93-98]() |
| `path` | Any non-flag argument is stored in `filename` to be opened later. | [src/tsapp.h:56]() |

**Sources:** [src/tsapp.h:44-58](), [src/tsapp.h:78-78](), [src/tsapp.h:93-98]()

---

## Single-Instance and IPC Mechanism

TreeSheets ensures a single running instance per user to prevent data corruption and coordinate file opening across the system.

### IPC Architecture

```mermaid
graph TD
    subgraph "NewProcess [TSApp]"
        Start["TSApp::OnInit()"]
        Check["wxSingleInstanceChecker::IsAnotherRunning()"]
        Client["wxClient::MakeConnection()"]
    end

    subgraph "ExistingProcess [TSApp]"
        Server["serv: IPCServer (wxServer)"]
        Accept["OnAcceptConnection(topic)"]
        Open["sys->Open(topic)"]
        Focus["sys->frame->DeIconize()"]
    end

    Start --> Check
    Check -- "Yes" --> Client
    Client -- "Send Filename as topic" --> Server
    Server --> Accept
    Accept --> Focus
    Accept --> Open
```

### Implementation Details
- **Service Name**: Uses port `"4242"` on Windows [src/tsapp.h:14]() and `"/tmp/TreeSheets-socket"` on Unix-like systems [src/tsapp.h:16]().
- **Identifier**: The instance checker uses `wxTheApp->GetAppName() + '-' + wxGetUserId()` [src/tsapp.h:61-62]().
- **Hand-off**: If another instance is detected, the new process sends the `filename` (or `"*"` if empty) via IPC and exits by returning `false` from `OnInit` [src/tsapp.h:63-69]().
- **Accepting Connections**: The `IPCServer::OnAcceptConnection` method restores the window and opens the passed file path [src/tsapp.h:1-7]().

**Sources:** [src/tsapp.h:1-23](), [src/tsapp.h:60-70]()

---

## Path and Resource Resolution

The application resolves its data and documentation paths dynamically to support portable mode and standard installations.

- **Executable Path**: Resolved via `wxStandardPaths::Get().GetExecutablePath()` [src/tsapp.h:31]().
- **Data Path**: `GetDataPath(relpath)` [src/tsapp.h:160-176]() checks for resources in the executable directory or the `TREESHEETS_DATADIR` defined during build [src/tsapp.h:165]().
- **Documentation Path**: `GetDocPath(relpath)` [src/tsapp.h:178-194]() specifically looks for examples and tutorial files, checking `TREESHEETS_DOCDIR` if available [src/tsapp.h:183]().
- **macOS Resources**: On Apple platforms, the path is adjusted from the binary location in `MacOS/` to the `Resources/` directory [src/tsapp.h:34-38]().

**Sources:** [src/tsapp.h:31-38](), [src/tsapp.h:160-194]()

---

## Internationalization Setup

Localization is initialized in `SetupInternationalization()` [src/tsapp.h:132-158]().

1. **Locale Initialization**: Calls `wxUILocale::UseDefault()` [src/tsapp.h:133]().
2. **Lookup Paths**: Adds standard lookup prefixes. On Linux, this includes `/usr`, `/usr/local`, and the compiled `LOCALEDIR` [src/tsapp.h:135-143]().
3. **Catalog Loading**: Adds the `translations` folder from the data path [src/tsapp.h:144]() and loads the `ts` catalog using the language defined in `sys->defaultlang` [src/tsapp.h:147-155]().

**Sources:** [src/tsapp.h:132-158]()

---

## Event Loop Entry

The transition from initialization to the interactive state occurs in `OnEventLoopEnter()` [src/tsapp.h:106-112]().

1. **Guard**: Uses `initiateventloop` flag to ensure logic runs only once [src/tsapp.h:107-108]().
2. **Frame Signal**: Calls `frame->AppOnEventLoopEnter()` to notify the UI frame to prepare for display [src/tsapp.h:109]().
3. **System Initialization**: Calls `sys->Init(filename)` to load the initial document or tutorial [src/tsapp.h:110]().
4. **macOS Handling**: On macOS, `MacOpenFiles` may trigger before the event loop, requiring a manual call to `initiateventloop` logic [src/tsapp.h:114-125]().

**Sources:** [src/tsapp.h:106-112](), [src/tsapp.h:114-125]()

---

## Shutdown and Cleanup

When the application is closed, the framework calls `OnExit()` [src/tsapp.h:127-130]().

1. **System Destruction**: The `System` singleton is reset using `sys.reset()` [src/tsapp.h:128]().
2. **Resource Cleanup**: The `TSFrame` destructor ensures UI resources like the `wxAuiManager` and notebook are released [src/tsframe.h:12]().
3. **Process Termination**: The `TSApp::OnExit` returns control to the operating system [src/tsapp.h:129]().

**Sources:** [src/tsapp.h:127-130](), [src/tsframe.h:1-12]()

---

# Page: Document Management

# Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/main.cpp
- src/system.h

</details>



## Purpose and Scope

This page documents the Document Management subsystem in TreeSheets, which handles the lifecycle of document objects, file I/O operations (load, save, autosave), and multi-document coordination. The `Document` class represents an individual TreeSheets file in memory, while the `System` singleton coordinates operations across multiple open documents and tabs.

For information about the cell tree data model within a document, see Grid and Cell Architecture. For rendering and display, see Rendering Pipeline. For undo/redo functionality, see Undo and Redo System.

---

## Document Class Structure

The `Document` class ([src/document.h:11-101]()) represents a single TreeSheets file in memory. It maintains the complete state of a document including the cell tree, selections, undo history, and file metadata.

### Core Document State

```mermaid
graph TB
    Document["Document [src/document.h]"]
    
    subgraph "Cell Tree"
        root["root: unique_ptr&lt;Cell&gt; [src/document.h:13]<br/>Root of document tree"]
    end
    
    subgraph "Selection State"
        selected["selected: Selection [src/document.h:16]<br/>Current selection"]
        hover["hover: Selection [src/document.h:15]<br/>Mouse hover position"]
        begindrag["begindrag: Selection [src/document.h:17]<br/>Drag start position"]
    end
    
    subgraph "Undo System"
        undolist["undolist: vector&lt;unique_ptr&lt;UndoItem&gt;&gt; [src/document.h:32]<br/>Undo stack"]
        redolist["redolist: vector&lt;unique_ptr&lt;UndoItem&gt;&gt; [src/document.h:33]<br/>Redo stack"]
    end
    
    subgraph "File Metadata"
        filename["filename: wxString [src/document.h:36]<br/>File path"]
        modified["modified: bool [src/document.h:40]<br/>Unsaved changes flag"]
        lastmodsinceautosave["lastmodsinceautosave: long [src/document.h:37]<br/>Time since last edit for autosave"]
        lastsave["lastsave: long [src/document.h:39]<br/>Timestamp of last save"]
    end
    
    subgraph "View State"
        drawpath["drawpath: vector&lt;Selection&gt; [src/document.h:34]<br/>Zoom path"]
        scrollx["scrollx, scrolly: int [src/document.h:19-20]<br/>Scroll position"]
        scaledviewingmode["scaledviewingmode: bool [src/document.h:76]<br/>Fit-to-screen mode"]
    end
    
    subgraph "UI Integration"
        canvas["canvas: TSCanvas* [src/document.h:12]<br/>Rendering canvas"]
    end
    
    Document --> root
    Document --> selected
    Document --> hover
    Document --> begindrag
    Document --> undolist
    Document --> redolist
    Document --> filename
    Document --> modified
    Document --> lastmodsinceautosave
    Document --> lastsave
    Document --> drawpath
    Document --> scrollx
    Document --> scaledviewingmode
    Document --> canvas
```

**Sources:** [src/document.h:11-101]()

### Key Document Members

| Member | Type | Purpose |
|--------|------|---------|
| `root` | `unique_ptr<Cell>` | Root cell of the document tree [src/document.h:13]() |
| `selected` | `Selection` | Currently selected cell(s) or text range [src/document.h:16]() |
| `hover` | `Selection` | Cell under mouse cursor [src/document.h:15]() |
| `filename` | `wxString` | Full path to the `.cts` file [src/document.h:36]() |
| `modified` | `bool` | Whether document has unsaved changes [src/document.h:40]() |
| `undolist` | `vector<unique_ptr<UndoItem>>` | Undo history stack [src/document.h:32]() |
| `redolist` | `vector<unique_ptr<UndoItem>>` | Redo history stack [src/document.h:33]() |
| `drawpath` | `vector<Selection>` | Navigation path for zoomed views [src/document.h:34]() |
| `canvas` | `TSCanvas*` | Associated rendering canvas widget [src/document.h:12]() |
| `lastmodsinceautosave` | `long` | Counter for modifications since last autosave [src/document.h:37]() |
| `tmpsavesuccess` | `bool` | Status of the last background save [src/document.h:41]() |

**Sources:** [src/document.h:11-84]()

---

## Document Lifecycle

The document lifecycle is managed through the `System` class, which handles creating new documents, loading from disk, and coordinating multiple tabs.

### Lifecycle State Transitions

```mermaid
stateDiagram-v2
    [*] --> NewDocument: "System::InitDB() [src/system.h:175]"
    [*] --> LoadDocument: "System::LoadDB() [src/system.h:187]"
    
    NewDocument --> Active: "Document::InitWith() [src/document.h:116]"
    LoadDocument --> Active: "Document::InitWith() [src/document.h:116]"
    
    Active --> Modified: User interaction
    Modified --> Active: "Document::SaveDB() [src/document.h:136]"
    
    Active --> [*]: "Document closure"
```

**Sources:** [src/document.h:116-123](), [src/system.h:175-186](), [src/system.h:187-341]()

### Document Creation

New documents are initialized via `System::InitDB()`:

1.  **Cell Initialization**: Creates a root `Cell` with a `Grid` of specified size [src/system.h:176-177]().
2.  **Tab Creation**: Calls `System::NewTabDoc()` to instantiate a `Document` and its associated `TSCanvas` [src/system.h:180]().
3.  **Document Initialization**: Calls `Document::InitWith()` to bind the root cell and set the initial filename/selection [src/document.h:116-120]().
4.  **Layout**: Triggers `UpdateLayout()` and `ScrollIfSelectionOutOfView()` to prepare the view [src/system.h:182-183]().

**Sources:** [src/system.h:118-122](), [src/system.h:175-186](), [src/document.h:116-123]()

### Document Loading

Documents are loaded from `.cts` files via `System::LoadDB()`:

```mermaid
sequenceDiagram
    participant S as "System [src/system.h]"
    participant F as "File System"
    participant D as "Document [src/document.h]"
    
    S->>F: Open wxFFileInputStream [src/system.h:215]
    S->>S: Validate "TSFF" header & version [src/system.h:225-228]
    S->>S: Read selection & zoom level [src/system.h:232-234]
    
    loop For each Image
        S->>S: Deserialize image data [src/system.h:236-265]
    end
    
    S->>F: Decompress Cell Tree (zlib) [src/system.h:269]
    S->>D: new Document() [src/system.h:298]
    S->>D: InitWith(root, filename, ...) [src/system.h:315]
    D->>D: ChangeFileName() [src/document.h:127]
```

**Sources:** [src/system.h:187-341](), [src/document.h:116-123]()

---

## File Operations

### The .cts Binary Format

TreeSheets uses a custom binary format defined in `SaveDB()` and `LoadDB()`.

| Component | Format/Type | Description |
|-----------|-------------|-------------|
| Header | `char[4]` | Constant "TSFF" [src/document.h:168]() |
| Version | `byte` | `TS_VERSION` (currently 25) [src/main.cpp:3](), [src/document.h:169-170]() |
| Selection | `byte[2]` | `selected.xs` and `selected.ys` [src/document.h:171-172]() |
| Zoom | `byte` | Current zoom level (size of `drawpath`) [src/document.h:173]() |
| Images | `variable` | Image list: type, scale, length, and raw data [src/document.h:176-185]() |
| Data Marker | `char` | Constant 'D' [src/document.h:187]() |
| Compressed | `zlib` | Recursive `Cell::Save` output and `tags` map [src/document.h:188-197]() |

**Sources:** [src/document.h:136-197](), [src/system.h:215-317]()

### Save Operation

The `Document::SaveDB()` method ([src/document.h:136-220]()) performs the following steps:
1.  **Filename Resolution**: Handles temporary file naming for autosave or "NewName" for safe saving [src/document.h:147-148]().
2.  **Stream Setup**: Opens a `wxFFileOutputStream` and writes the uncompressed header [src/document.h:152-173]().
3.  **Image Persistence**: Iterates the global `imagelist`, saving only images referenced by the document [src/document.h:176-185]().
4.  **Compression**: Wraps the stream in a `wxZlibOutputStream` (level 9) [src/document.h:188]().
5.  **Tree Serialization**: Calls `root->Save(dos, ocs)` to recursively write cells [src/document.h:191]().
6.  **Metadata**: Writes the document `tags` map [src/document.h:192-195]().
7.  **Finalization**: Renames the temporary save file to the target filename [src/document.h:207]().

**Sources:** [src/document.h:136-220]()

### Autosave Mechanism

TreeSheets features an automatic background saving mechanism to prevent data loss.

-   **Timer**: `System::every_second_timer` triggers `System::SaveCheck()` every 1000ms [src/system.h:52-57]().
-   **Check**: `SaveCheck()` iterates through all open tabs and calls `Document::AutoSave()` [src/system.h:378-383]().
-   **Trigger**: `AutoSave()` initiates a save to a `.tmp` file if the document is modified and the `autosave` preference is enabled [src/document.h:773-774]().
-   **Recovery**: On `LoadDB()`, if a `.tmp` version of the file exists, the system prompts the user to load it instead of the original [src/system.h:190-194]().

**Sources:** [src/system.h:52-57](), [src/system.h:378-383](), [src/document.h:771-778](), [src/system.h:190-194]()

---

## Multi-Document Management

The `System` class coordinates multiple documents using `wxAuiNotebook`.

### Multi-Document Architecture

```mermaid
graph LR
    System["System Singleton [src/system.h]"]
    Frame["TSFrame [src/system.h:2]"]
    Notebook["wxAuiNotebook [src/system.h:139]"]
    
    System --> Frame
    Frame --> Notebook
    
    subgraph "Tabs"
        Canvas1["TSCanvas (Doc 1)"]
        Canvas2["TSCanvas (Doc 2)"]
    end
    
    Notebook --> Canvas1
    Notebook --> Canvas2
    
    System -.->|"Coordination"| Canvas1
    System -.->|"Coordination"| Canvas2
```

**Sources:** [src/system.h:1-122](), [src/system.h:139-145]()

### Key Multi-Document Functions

-   **`NewTabDoc()`**: Creates a new `Document` object, adds a tab to the notebook, and returns the document pointer [src/system.h:118-122]().
-   **`Init()`**: The startup routine that restores previously open files from the configuration (`lastopenfile_n`) [src/system.h:124-148]().
-   **`SaveAll()`**: Iterates through all notebook pages and triggers `SaveDB()` for every document [src/system.h:385-390]().

**Sources:** [src/system.h:118-154](), [src/system.h:385-390]()

---

## Summary: Key Classes and Methods

### Document Class

| Method | Location | Purpose |
|--------|----------|---------|
| `InitWith()` | [src/document.h:116]() | Binds a root cell and filename to the document instance. |
| `SaveDB()` | [src/document.h:136]() | Serializes the document to the `.cts` format. |
| `AutoSave()` | [src/document.h:771]() | Handles background temporary saves. |
| `UpdateFileName()` | [src/document.h:122]() | Updates the tab title with filename and modification markers (`*` or `+`). |
| `ChangeFileName()` | [src/document.h:127]() | Sets a new filename and ensures the `.cts` extension. |

**Sources:** [src/document.h:11-135](), [src/document.h:136-220](), [src/document.h:771-778]()

### System Class

| Method | Location | Purpose |
|--------|----------|---------|
| `InitDB()` | [src/system.h:175]() | Creates a fresh document with an empty grid. |
| `LoadDB()` | [src/system.h:187]() | Deserializes a `.cts` file into a new document tab. |
| `SaveCheck()` | [src/system.h:378]() | Orchestrates periodic autosaves across all open documents. |
| `NewTabDoc()` | [src/system.h:118]() | Factory for `Document` instances within the UI frame. |

**Sources:** [src/system.h:118-122](), [src/system.h:175-341](), [src/system.h:378-383]()

---

# Page: System State Management

# System State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/main.cpp
- src/system.h

</details>



The `System` singleton manages application-wide state, configuration persistence, resource management, and cross-document services in TreeSheets. It serves as the central coordination point for global resources including the image deduplication registry, clipboard state, configuration settings, and the evaluator engine.

For document-specific state management, see Document Management. For application initialization and shutdown, see Application Lifecycle.

---

## System Singleton Architecture

The `System` struct is instantiated as a global singleton accessible via the `sys` pointer throughout the codebase. It is created during `TSApp::OnInit` and deleted during `TSApp::OnExit`. It owns resources that must be shared across all open documents and provides services that transcend individual document boundaries.

Title: System Singleton Component Relationships
```mermaid
graph TB
    ["TSApp"] -- "creates" --> sys["System* sys (Global Singleton)"]
    sys -- "frame" --> ["TSFrame* frame"]
    sys -- "cfg" --> ["unique_ptr&lt;wxConfigBase&gt; cfg"]
    sys -- "imagelist" --> ["vector&lt;unique_ptr&lt;Image&gt;&gt; imagelist"]
    sys -- "evaluator" --> ["Evaluator evaluator"]
    sys -- "cellclipboard" --> ["unique_ptr&lt;Cell&gt; cellclipboard"]
    sys -- "every_second_timer" --> timer["TimerStruct : wxTimer"]
    
    timer -.->|"Notify()"| sys
    sys -.->|"SaveCheck()"| sys
    ["unique_ptr&lt;wxConfigBase&gt; cfg"] -.->|"Flush()"| sys
```

**Sources:** [src/system.h:1-20](), [src/system.h:52-57](), [src/system.h:65-67]()

---

## System Initialization

The `System` constructor accepts a `portable` flag to determine the configuration storage strategy. In portable mode, settings are stored in a local `TreeSheets.ini` file; otherwise, the platform-specific registry/preferences system is used [src/system.h:65-67]().

Title: System Configuration and Resource Initialization
```mermaid
graph LR
    Constructor["System(bool portable)"]
    wxFileConfig["wxFileConfig<br/>TreeSheets.ini"]
    wxConfig["wxFileConfig<br/>Platform Default"]
    ReadSettings["Load Settings<br/>cfg-&gt;Read()"]
    InitPens["Initialize Pens<br/>UpdatePens()"]
    CheckDarkMode["Check Dark Mode<br/>wxSystemSettings"]
    
    Constructor -->|"portable=true"| wxFileConfig
    Constructor -->|"portable=false"| wxConfig
    Constructor --> ReadSettings
    Constructor --> InitPens
    Constructor --> CheckDarkMode
```

The constructor reads approximately 30+ configuration values from persistent storage, including fonts, colors, behavioral flags, and UI preferences.

**Key initialization steps:**

| Step | Action | Code Location |
|------|--------|---------------|
| 1. Create config backend | `wxFileConfig` instantiation | [src/system.h:65-67]() |
| 2. Initialize pen styles | Dashed patterns for gridlines and selection | [src/system.h:68-70]() |
| 3. Load settings | Call `cfg->Read()` for each setting | [src/system.h:72-101]() |
| 4. Detect dark mode | Check `wxSystemSettings::GetAppearance().IsDark()` | [src/system.h:107]() |

**Sources:** [src/system.h:65-116]()

---

## Configuration Management

The `System` uses wxWidgets' `wxConfigBase` interface to persist application settings across sessions. Each setting is read during initialization and written when modified.

### Configuration Storage Format

Title: Persistent Configuration Mapping
```mermaid
graph TB
    subgraph "Configuration Keys (cfg->Read/Write)"
        defaultfont["defaultfont"]
        defaultfixedfont["defaultfixedfont"]
        defaultlang["defaultlang"]
        roundness["roundness"]
        autosave["autosave"]
        makebaks["makebaks"]
        centered["centered"]
        customcolor["customcolor"]
        cursorcolor["cursorcolor"]
        numopenfiles["numopenfiles"]
        lastopenfile["lastopenfile_{i}"]
    end
    
    cfg["unique_ptr&lt;wxConfigBase&gt; cfg"]
    
    cfg --> defaultfont
    cfg --> defaultfixedfont
    cfg --> defaultlang
    cfg --> roundness
    cfg --> autosave
    cfg --> makebaks
    cfg --> centered
    cfg --> customcolor
    cfg --> cursorcolor
    cfg --> numopenfiles
    cfg --> lastopenfile
```

### Configuration Categories

| Category | Settings | Purpose |
|----------|----------|---------|
| **Fonts** | `defaultfont`, `defaultfixedfont`, `defaultlang` | Text rendering and localization [src/system.h:3-11]() |
| **Behavior** | `autosave`, `makebaks`, `zoomscroll`, `thinselc`, `centered`, `fswatch` | Application behavior flags [src/system.h:29-38]() |
| **Appearance** | `roundness`, `customcolor`, `cursorcolor`, `followdarkmode`, `showtoolbar`, `showstatusbar` | Visual preferences [src/system.h:27-63]() |
| **Advanced** | `defaultmaxcolwidth`, `fastrender`, `casesensitivesearch`, `autohtmlexport` | Performance and workflow [src/system.h:28-42]() |
| **Session** | `numopenfiles`, `lastopenfile_%d` | Recent file tracking [src/system.h:127-133]() |

**Sources:** [src/system.h:3-101](), [src/system.h:127-133]()

---

## Image Management and Deduplication

The `System` maintains a global `imagelist` vector that implements image deduplication [src/system.h:18](). When a document is saved, the system refreshes reference counts to ensure only used images are persisted.

### Image Metadata and Persistence

The `Image` struct (referenced in Document save logic) contains data and scaling information used during serialization.

| Property | Description | Code Location |
|----------|-------------|---------------|
| `type` | Image format ('I' for PNG, 'J' for JPEG) | [src/document.h:178](), [src/main.cpp:32-33]() |
| `display_scale` | User-specified scaling factor | [src/document.h:179]() |
| `data` | Raw image bytes | [src/document.h:182]() |
| `trefc` | Reference count used during save to prune unused images | [src/document.h:177]() |

**Reference counting during save:**

Title: Image Serialization Reference Counting
```mermaid
sequenceDiagram
    participant Doc as Document
    participant Sys as System
    participant IL as imagelist
    
    Doc->>Doc: RefreshImageRefCount(true)
    Note over Doc, IL: Sets all trefc = 0 then traverses cells
    Doc->>Doc: SaveDB()
    loop For each image in sys->imagelist
        alt image.trefc > 0
            Doc->>Doc: Write image data to fos
            Doc->>Doc: Set image.savedindex = realindex++
        else image.trefc == 0
            Doc->>Doc: Skip image
        end
    end
```

**Sources:** [src/system.h:18-19](), [src/document.h:174-185](), [src/main.cpp:32-33]()

---

## Clipboard State Management

The `System` manages two clipboard representations: a text copy (`clipboardcopy`) for simple text operations and a deep cell copy (`cellclipboard`) for structural paste operations.

### Clipboard State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `clipboardcopy` | `wxString` | Text representation of last copy [src/system.h:16]() |
| `cellclipboard` | `unique_ptr<Cell>` | Cloned cell tree for structural paste [src/system.h:17]() |

During structural copy operations, the selected cell is cloned into `sys->cellclipboard`. During paste, the system can restore the entire hierarchy from this clone.

**Sources:** [src/system.h:16-17]()

---

## Document Lifecycle Operations

The `System` provides document-level operations that span multiple tabs and manage the document lifecycle.

### Document Creation and Loading

Title: Document Creation and Loading Data Flow
```mermaid
graph TB
    InitDB["System::InitDB(sizex, sizey)"]
    NewTabDoc["System::NewTabDoc(append)"]
    LoadDB["System::LoadDB(filename)"]
    
    CreateCell["new Cell with Grid"]
    CreateDoc["new Document"]
    AddToNotebook["frame->NewTab(doc)"]
    
    ParseFile["Parse TSFF header"]
    
    InitDB --> CreateCell
    InitDB --> NewTabDoc
    NewTabDoc --> CreateDoc
    NewTabDoc --> AddToNotebook
    
    LoadDB --> ParseFile
    ParseFile --> NewTabDoc
```

**Key operations:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `InitDB(sizex, sizey)` | Create new document with empty grid [src/system.h:175-184]() | `unique_ptr<Cell>&` (root) |
| `NewTabDoc(append)` | Create Document and add to notebook [src/system.h:118-122]() | `Document*` |
| `LoadDB(filename)` | Load .cts file into new tab (defined in system.cpp) | `bool` |

**Sources:** [src/system.h:118-122](), [src/system.h:175-184]()

---

## Auto-Save and Periodic Tasks

The `System` runs a timer (`every_second_timer`) that fires every second to perform auto-save checks and flush configuration changes to disk.

Title: Periodic Background Tasks
```mermaid
sequenceDiagram
    participant Timer as TimerStruct : wxTimer
    participant Sys as System
    participant Cfg as wxConfigBase
    
    activate Timer
    Timer->>Timer: Notify() every 1000ms
    Timer->>Sys: SaveCheck()
    Note over Sys, Cfg: SaveCheck triggers Document::SaveDB if modified
    Timer->>Cfg: Flush()
    deactivate Timer
```

**Sources:** [src/system.h:52-57](), [src/system.h:147]()

---

## UI State: Pens, Colors, and Fonts

The `System` maintains global UI state that affects rendering across all documents.

### Pen Definitions

The `System` initializes specific pens for rendering the grid and selections:
- `pen_gridborder`: Color `0xb5a6a4` [src/system.h:23]()
- `pen_gridlines`: Color `0xe5b7b0`, dashed style [src/system.h:26, 112-115]()
- `pen_thinselect`: Color `*wxLIGHT_GREY`, dashed style [src/system.h:24, 68-70]()
- `pen_tinytext`: Color `0x808080UL` [src/system.h:22]()

### Color State Variables

| Variable | Type | Purpose | Default |
|----------|------|---------|---------|
| `lastcellcolor` | `int` | Last used cell background [src/system.h:58]() | `0xFFFFFF` |
| `lasttextcolor` | `int` | Last used text color [src/system.h:59]() | `0` |
| `lastbordcolor` | `int` | Last used border color [src/system.h:60]() | `0xA0A0A0` |
| `customcolor` | `int` | User's custom color [src/system.h:62]() | `0xFFFFFF` |
| `cursorcolor` | `int` | Cursor highlight color [src/system.h:63]() | `0x00FF00` |

**Sources:** [src/system.h:22-26](), [src/system.h:58-63](), [src/system.h:68-73](), [src/system.h:110-116](), [src/main.cpp:19-21]()

---

## Search and Evaluation State

Global search state is maintained in the `System` to allow search operations to be consistent across the application.

| Variable | Purpose |
|----------|---------|
| `searchstring` | Current search query [src/system.h:12]() |
| `casesensitivesearch` | Whether search is case-sensitive [src/system.h:40]() |
| `darkennonmatchingcells` | Visual filter mode flag [src/system.h:41]() |
| `evaluator` | Global formula evaluation engine [src/system.h:15]() |

The `Evaluator` is initialized once during `System::Init()` via `evaluator.Init()` [src/system.h:125]().

**Sources:** [src/system.h:12-15](), [src/system.h:40-41](), [src/system.h:125]()

---

## System Initialization Flow

Title: Application Startup Sequence
```mermaid
sequenceDiagram
    participant App as TSApp
    participant Sys as System
    participant Eval as Evaluator
    participant Cfg as wxConfigBase
    
    App->>Sys: new System(portable)
    Sys->>Cfg: Create wxFileConfig("TreeSheets.ini") OR wxFileConfig("TreeSheets")
    Sys->>Cfg: Read settings (font, colors, flags)
    
    App->>Sys: Init(filename)
    Sys->>Eval: evaluator.Init()
    Sys->>Cfg: Read "numopenfiles"
    loop i < numopenfiles
        Sys->>Sys: LoadDB(lastopenfile_i)
    end
    alt filename provided via CLI
        Sys->>Sys: LoadDB(filename)
    end
    alt No documents open
        Sys->>Sys: LoadTutorial()
    end
    Sys->>Sys: every_second_timer.Start(1000)
```

**Sources:** [src/system.h:65-108](), [src/system.h:124-148]()

---

# Page: Utility Layer

# Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/stdafx.cpp
- src/stdafx.h
- src/threadpool.h
- src/tools.h

</details>



## Purpose and Scope

The Utility Layer provides foundational infrastructure used throughout the TreeSheets codebase. This layer consists of precompiled headers ([src/stdafx.h:1-90]()), utility macros and helper functions ([src/tools.h:1-95]()), and a thread pool for concurrent operations ([src/threadpool.h:1-53]()). These utilities abstract platform differences, provide common programming patterns, and optimize compilation times.

TreeSheets also integrates the **StackWalker** library for Windows-specific crash reporting, providing automated stack trace generation to aid in debugging field issues.

---

## Component Overview

### Utility Layer Architecture

The utility layer forms the foundation of the TreeSheets architecture, with `stdafx.h` serving as the central inclusion point for all external dependencies and internal utilities.

```mermaid
graph TB
    subgraph "Utility_Layer"
        stdafx["stdafx.h (Precompiled Headers)"]
        tools["tools.h (Macros & Helpers)"]
        threadpool["threadpool.h (Thread Pool)"]
    end
    
    subgraph "External_Dependencies"
        wx["wxWidgets Headers"]
        stl["C++ Standard Library"]
        platform["Platform-Specific (winuser.h, mach-o/dyld.h)"]
    end
    
    subgraph "Core_System_Components"
        tsapp["TSApp"]
        system["System"]
        document["Document"]
    end
    
    stdafx -->|includes| wx
    stdafx -->|includes| stl
    stdafx -->|includes| platform
    stdafx -->|includes| tools
    stdafx -->|includes| threadpool
    
    tsapp -->|uses| stdafx
    system -->|uses| stdafx
    document -->|uses| stdafx
    
    system -->|uses| tools
    system -->|uses| threadpool
```

Sources: [src/stdafx.h:1-90](), [src/tools.h:1-95](), [src/threadpool.h:1-53]()

---

## Precompiled Headers (stdafx.h)

The `stdafx.h` file implements the precompiled header pattern to improve compilation times by pre-compiling frequently used headers into a binary format.

### Header Organization

The precompiled header systematically includes all external dependencies and internal utilities in a specific order.

```mermaid
graph TD
    stdafx["stdafx.h"]
    
    subgraph "Platform_Security"
        crt["_CRT_SECURE_NO_WARNINGS"]
        scl["_SCL_SECURE_NO_WARNINGS"]
    end
    
    subgraph "wxWidgets_Core"
        wxbase["wx/wx.h (Base Framework)"]
        wxaui["wx/aui/aui.h (Advanced UI)"]
        wxxml["wx/xml/xml.h (XML Parser)"]
    end
    
    subgraph "wxWidgets_Extended"
        wxconfig["wx/config.h (Configuration)"]
        wxclipbrd["wx/clipbrd.h (Clipboard)"]
        wxtranslation["wx/translation.h (I18N)"]
    end
    
    subgraph "STL"
        containers["vector, map, set, queue"]
        concurrency["thread, mutex, future"]
        utilities["memory, functional, algorithm"]
    end
    
    subgraph "Platform-Specific_Headers"
        win32["winuser.h, imm.h (Windows)"]
        macos["mach-o/dyld.h (macOS)"]
    end
    
    subgraph "Internal_Utilities"
        tp["threadpool.h"]
        tl["tools.h"]
    end
    
    stdafx --> crt
    stdafx --> wxbase
    stdafx --> containers
    stdafx --> win32
    stdafx --> tp
```

Sources: [src/stdafx.h:1-90]()

### Platform-Specific Includes

The precompiled header handles platform differences through conditional compilation:

| Platform | Preprocessor Symbol | Specific Includes |
|----------|-------------------|-------------------|
| Windows | `_WIN32` | `winuser.h`, `imm.h`, `wx/msw/dc.h`, `wx/msw/regconf.h` |
| macOS | `__WXMAC__` | `mach-o/dyld.h` |

On Windows, the code includes:
- `winuser.h`: Windows user interface functions [src/stdafx.h:27]().
- `imm.h`: Input Method Manager for international text input [src/stdafx.h:28]().
- `wx/msw/dc.h`: Windows-specific device context extensions [src/stdafx.h:29]().
- `wx/msw/regconf.h`: Windows registry-based configuration [src/stdafx.h:30]().

On macOS, it includes:
- `mach-o/dyld.h`: Dynamic loader functions [src/stdafx.h:84]().

Sources: [src/stdafx.h:3-6](), [src/stdafx.h:26-31](), [src/stdafx.h:83-85]()

---

## Helper Functions and Macros (tools.h)

The `tools.h` header provides a collection of commonly used macros and utility functions that simplify code throughout the TreeSheets codebase.

### Control Flow and Debugging

TreeSheets uses several macros to streamline common operations:

**Looping Macros:**
- `loop(i, m)`: Standard integer loop from 0 to `m-1` [src/tools.h:12]().
- `loopv(i, v)`: Iterate vector `v` by index [src/tools.h:13]().
- `loopvrev(i, v)`: Reverse vector iteration [src/tools.h:14]().

**Debug Assertions:**
- `ASSERT(c)`: Expands to `assert(c)` in debug builds, and is a no-op in release [src/tools.h:5-10]().

### Memory and Data Utilities

**Memory Management:**
- `DELETEP(p)`: Safely deletes a pointer and sets it to `nullptr` [src/tools.h:26-32]().

**Math and Clamping:**
- `sign(x)`: Returns -1 for negative values, 1 otherwise [src/tools.h:16]().
- `bound(v, a, s, e)`: Increments `v` by `a` and clamps the result between start `s` and end `e` [src/tools.h:34-39]().

### Platform Abstraction

| Macro | Windows/Mac | Linux/GTK | Purpose |
|-------|---------|-----------|---------|
| `LINE_SEPARATOR` | `"\n"` | `"\r\n"` | Handles cross-platform line breaks [src/tools.h:45-49]() |
| `PATH_SEPARATOR` | `"\\"` | `"/"` | Handles filesystem path syntax [src/tools.h:51-54]() |

### Core Utility Functions

- `loadfile(fn, lenret)`: Loads a binary file into a newly allocated buffer using `fopen` and `fread`. It ensures the buffer is null-terminated [src/tools.h:65-85]().
- `FNV1A64(data, size)`: Computes a 64-bit FNV-1a hash, used for image deduplication and hashing data [src/tools.h:87-94]().
- `swap_(a, b)`: A template-based swap implementation [src/tools.h:59-63]().

Sources: [src/tools.h:1-95]()

---

## Thread Pool (threadpool.h)

The `ThreadPool` class provides a mechanism for executing tasks concurrently across multiple CPU cores.

### Architecture and Data Flow

The thread pool maintains a queue of tasks and a pool of worker threads that consume them.

```mermaid
graph TB
    subgraph "ThreadPool_Class"
        constructor["ThreadPool::ThreadPool(size_t threads)"]
        enqueue["ThreadPool::enqueue(F&& f, Args&&... args)"]
        destructor["ThreadPool::~ThreadPool()"]
    end
    
    subgraph "Internal_State"
        workers["std::vector<std::thread> workers"]
        tasks["std::queue<std::function<void()>> tasks"]
        mutex["std::mutex queue_mutex"]
        condition["std::condition_variable condition"]
        stop_flag["bool stop"]
    end
    
    constructor -->|populates| workers
    enqueue -->|locks| mutex
    enqueue -->|pushes_to| tasks
    enqueue -->|notifies| condition
    destructor -->|sets| stop_flag
    destructor -->|notifies_all| condition
    destructor -->|joins| workers
```

### Key Operations

- **Construction**: The `ThreadPool::ThreadPool(size_t threads)` constructor launches the specified number of worker threads. Each thread runs an infinite loop that waits on a `std::condition_variable` until a task is available or the `stop` flag is set [src/threadpool.h:8-23]().
- **Task Submission**: The `ThreadPool::enqueue` method accepts a function and its arguments, wraps them in a `std::packaged_task`, and returns a `std::future`. This allows the caller to retrieve the result of the asynchronous operation later [src/threadpool.h:25-43]().
- **Shutdown**: The `ThreadPool::~ThreadPool()` destructor sets the `stop` flag to true, notifies all waiting threads via `condition.notify_all()`, and joins each worker thread to ensure clean termination [src/threadpool.h:45-52]().

Sources: [src/threadpool.h:1-53]()

---

## Crash Reporting (StackWalker)

On Windows platforms, TreeSheets integrates the **StackWalker** library. While the implementation resides in the `thirdparty` directory, it is leveraged to provide detailed crash reports.

When an unhandled exception or crash occurs, StackWalker traverses the call stack to generate a human-readable report including function names, source file paths, and line numbers. This is critical for debugging release builds. The `stdafx.h` file ensures that relevant Windows headers like `winuser.h` are available to support these debugging features [src/stdafx.h:26-31]().

Sources: [src/stdafx.h:26-31]()

---

# Page: Data Model and Rendering

# Data Model and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/main.cpp
- src/system.h
- src/text.h

</details>



This page provides a comprehensive overview of TreeSheets' hierarchical data structures and the rendering system that displays them. The document covers the core Cell/Grid architecture, text formatting, the evaluation system, selection tracking, and the multi-phase rendering pipeline that transforms the data model into pixels on screen.

For detailed information about specific subsystems, see:
- [Grid and Cell Architecture](#3.1) — Recursive Grid-Cell data model and hierarchical organization.
- [Text and Formatting](#3.2) — Text class, styled text support, and rich formatting.
- [Evaluation System](#3.3) — Formula evaluation engine and cell types.
- [Selection System](#3.4) — Selection class and cursor management.
- [Rendering Pipeline](#3.5) — Rendering process from layout to paint.
- [Layout Calculation](#3.6) — Explain the layout algorithms and hierarchical resolution.
- [Image Management](#3.7) — Global image list and deduplication.
- [Undo and Redo System](#3.8) — Undo/redo architecture and state restoration.

---

## Overview

TreeSheets implements a hierarchical spreadsheet using a recursive data model where cells can contain both text and grids of sub-cells. The rendering system uses a two-phase approach: layout calculation determines sizes and positions, followed by rendering which draws the visual output.

**Core Data Structures:**

| Class | File | Purpose |
|-------|------|---------|
| `Cell` | [src/cell.h:22]() | Container for text, grid, formatting, and parent reference |
| `Grid` | [src/grid.h:1]() | 2D array of cells with layout metadata |
| `Text` | [src/text.h:1]() | String content, styling bits, images, and text operations |
| `Document` | [src/document.h:11]() | Main document controller, owns the root cell and undo history |
| `Evaluator` | [src/evaluator.h:22]() | Executes formulas and operations on cell data |

Sources: [src/cell.h:22-43](), [src/grid.h:1-19](), [src/text.h:1-9](), [src/document.h:11-45](), [src/evaluator.h:22-25]()

---

## Cell and Grid Recursive Structure

### Data Model Architecture

```mermaid
graph TD
    Document["Document<br/>(owns root Cell)"]
    RootCell["Cell (root)<br/>parent = nullptr<br/>text: Text<br/>grid: Grid*"]
    RootGrid["Grid<br/>xs=3, ys=2<br/>cells: vector&lt;unique_ptr&lt;Cell&gt;&gt;"]
    
    Cell00["Cell[0,0]<br/>text='Header'<br/>grid=nullptr"]
    Cell10["Cell[1,0]<br/>text='Item 1'<br/>grid: Grid*"]
    Cell20["Cell[2,0]<br/>text='Item 2'<br/>grid=nullptr"]
    Cell01["Cell[0,1]<br/>text='Total'<br/>grid=nullptr"]
    Cell11["Cell[1,1]<br/>celltype=CT_CODE<br/>text='+'<br/>grid=nullptr"]
    Cell21["Cell[2,1]<br/>text='100'<br/>grid=nullptr"]
    
    SubGrid["Grid (in Cell[1,0])<br/>xs=2, ys=1<br/>cells: vector&lt;unique_ptr&lt;Cell&gt;&gt;"]
    SubCell0["Cell[0,0]<br/>text='A'"]
    SubCell1["Cell[1,0]<br/>text='B'"]
    
    Document --> RootCell
    RootCell --> RootGrid
    RootGrid --> Cell00
    RootGrid --> Cell10
    RootGrid --> Cell20
    RootGrid --> Cell01
    RootGrid --> Cell11
    RootGrid --> Cell21
    
    Cell10 --> SubGrid
    SubGrid --> SubCell0
    SubGrid --> SubCell1
    
    Cell00 -.parent.-> RootCell
    Cell10 -.parent.-> RootCell
    SubCell0 -.parent.-> Cell10
    SubCell1 -.parent.-> Cell10
```

**Recursive Cell/Grid Structure**

The data model forms a tree where:
- Each `Cell` optionally points to a `Grid` via `Cell::grid` [src/cell.h:35]().
- Each `Grid` owns a 2D array of `Cell` objects via `Grid::cells` [src/grid.h:5]().
- Each `Cell` points to its parent via `Cell::parent` [src/cell.h:23]().
- The root `Cell` is managed by `Document::root` [src/document.h:13]().

This enables arbitrary nesting depth with efficient navigation both up (via parent pointers) and down (via grid arrays).

Sources: [src/cell.h:22-35](), [src/grid.h:1-5](), [src/document.h:13-13]()

### Cell Class Members

```mermaid
classDiagram
    class Cell {
        +Cell* parent
        +Text text
        +Grid* grid
        +int sx, sy, ox, oy
        +int celltype
        +uint cellcolor
        +uint actualcellcolor
        +bool tiny
        +bool verticaltextandgrid
        +wxUint8 drawstyle
        +Layout(doc, dc, depth, maxcolwidth, forcetiny)
        +Render(doc, bx, by, dc, depth, ...)
    }
    
    class Grid {
        +Cell* cell
        +vector~unique_ptr~Cell~~ cells
        +vector~int~ colwidths
        +int xs, ys
        +int bordercolor
        +bool folded
        +Layout(doc, dc, depth, sx, sy, ...)
        +Render(doc, bx, by, dc, depth, ...)
        +C(x, y) Cell*
    }
    
    class Text {
        +Cell* cell
        +wxString t
        +Image* image
        +int relsize
        +int stylebits
        +TextSize(dc, sx, sy, ...)
        +Render(doc, bx, by, depth, dc, ...)
    }
    
    Cell --> Grid : "grid pointer"
    Cell --> Text : "text member"
    Grid --> Cell : "cells vector"
    Text --> Cell : "back pointer"
```

**Key Members:**

- **Position/Size**: `ox`, `oy` (offsets), `sx`, `sy` (dimensions) [src/cell.h:24-27]().
- **Content**: `text` (Text struct), `grid` (Grid pointer for sub-cells) [src/cell.h:34-35]().
- **Navigation**: `parent` (containing Cell) [src/cell.h:23]().
- **Appearance**: `cellcolor`, `actualcellcolor`, `drawstyle` (DS_GRID, DS_BLOBSHIER, DS_BLOBLINE) [src/cell.h:36-41]().
- **Type**: `celltype` (CT_DATA, CT_CODE, CT_VARD, CT_VARU, CT_VIEWH, CT_VIEWV) [src/cell.h:9]().

Sources: [src/cell.h:9-42](), [src/grid.h:1-18](), [src/text.h:1-7]()

---

## Text and Styling System

### Text Structure

The `Text` class holds string content and formatting:

```mermaid
graph LR
    Text["Text"]
    String["wxString t<br/>'Hello World'"]
    RelSize["int relsize<br/>-2 to +5"]
    StyleBits["int stylebits<br/>STYLE_BOLD | STYLE_ITALIC"]
    Image["Image* image<br/>(optional)"]
    
    Text --> String
    Text --> RelSize
    Text --> StyleBits
    Text --> Image
```

**Style Bits:**
Style bits are used to track rich text formatting, such as `STYLE_BOLD`, `STYLE_ITALIC`, `STYLE_FIXED`, `STYLE_UNDERLINE`, and `STYLE_STRIKETHRU` [src/main.cpp:267-273]().

**Relative Size:**
- Base text size is managed globally via `g_deftextsize` [src/system.h:92]().
- `relsize` is adjusted based on zoom depth and user input via `Text::RelSize` [src/text.h:88-91]().

Sources: [src/text.h:1-9](), [src/text.h:88-91](), [src/system.h:92](), [src/main.cpp:267-273]()

---

## Cell Types and Evaluation

### Cell Type Enumeration

```mermaid
graph TD
    CellTypes["Cell Types<br/>(celltype enum)"]
    
    CT_DATA["CT_DATA (0)<br/>Plain data cell"]
    CT_CODE["CT_CODE (1)<br/>Operation cell"]
    CT_VARD["CT_VARD (2)<br/>Variable assign"]
    CT_VIEWH["CT_VIEWH (3)<br/>Horizontal View"]
    CT_VARU["CT_VARU (4)<br/>Variable read"]
    CT_VIEWV["CT_VIEWV (5)<br/>Vertical View"]
    
    CellTypes --> CT_DATA
    CellTypes --> CT_CODE
    CellTypes --> CT_VARD
    CellTypes --> CT_VIEWH
    CellTypes --> CT_VARU
    CellTypes --> CT_VIEWV
```

**Color Coding in Render:** [src/cell.h:138-145]()
- `CT_VARD`: Red (0xFF8080)
- `CT_VARU`: Light red (0xFFA0A0)
- `CT_VIEWH/CT_VIEWV`: Green (0x80FF80)
- `CT_CODE`: Blue (0x8080FF)
- `CT_DATA`: User-specified `cellcolor`

Sources: [src/cell.h:9-14](), [src/cell.h:138-145]()

### Evaluator Operations

The `Evaluator` class processes cells based on their content and type. It maintains native operations in `OperationMap ops` and variables in `VariableMap vars` [src/evaluator.h:23-24]().

**Evaluation Flow:**
1. `Evaluator::InferCellType` determines if text represents an operation [src/evaluator.h:74-80]().
2. `Evaluator::Execute` runs the logic associated with an `Operation` [src/evaluator.h:112-163]().
3. Results are returned as new `Cell` objects or modified in-place.

Sources: [src/evaluator.h:1-163]()

---

## Selection System

The `Selection` class tracks the active area of the document.

**Selection Components:** [src/document.h:14-17]()
- `selected`: The current primary selection.
- `hover`: The cell currently under the mouse.
- `begindrag`: The starting point of a drag operation.

The selection can be a single cell, a range of cells, or a text cursor within a cell. Navigation and selection management are handled via `Document::SetSelect` and `Document::InitCellSelect` [src/document.h:105-114]().

Sources: [src/document.h:14-17](), [src/document.h:105-114]()

---

## Rendering Pipeline

### Two-Phase Rendering

```mermaid
sequenceDiagram
    participant Doc as Document
    participant Cell as Cell/Grid
    participant DC as wxDC
    
    Note over Doc,DC: Phase 1: Layout
    Doc->>Cell: Layout(dc, depth, maxcolwidth, forcetiny)
    Cell->>Cell: Calculate text size via Text::TextSize()
    opt Has Grid
        Cell->>Cell: grid->Layout(dc, depth, sx, sy, ...)
    end
    
    Note over Doc,DC: Phase 2: Render
    Doc->>Cell: Render(dc, bx, by, depth, ...)
    Cell->>DC: Draw background via DrawRectangle()
    Cell->>Cell: text.Render(dc, bx, by, ...)
    opt Has Grid
        Cell->>Cell: grid->Render(dc, bx, by, ...)
        loop Each cell in grid
            Cell->>Cell: Recursive Render()
        end
    end
```

**Layout Phase** ([src/cell.h:88-133](), [src/grid.h:118-162]()):
1. Text size calculation via `Text::TextSize()` [src/text.h:159-179]().
2. Image size query via `treesheets::System::ImageSize()` [src/cell.h:93]().
3. Recursive grid layout via `Grid::Layout()` [src/grid.h:118-162]().
4. Store results in `sx`, `sy` (dimensions) and `ox`, `oy` (offsets).

**Render Phase** ([src/cell.h:135-185](), [src/grid.h:164-176]()):
1. Determine `actualcellcolor` based on `celltype` [src/cell.h:138-145]().
2. Draw background via `DrawRectangle()` [src/cell.h:161]().
3. Render text content via `Text::Render()` [src/text.h:187-232]().
4. Recursively render sub-grids via `Grid::Render()` [src/grid.h:164-176]().

Sources: [src/cell.h:88-185](), [src/grid.h:118-176](), [src/text.h:159-232]()

---

## Memory and State Management

### Undo and Redo System

TreeSheets uses a snapshot-based undo system. The `UndoItem` structure stores a clone of a cell and the selection state at that time [src/document.h:1-9]().

- `undolist`: Stack of previous states [src/document.h:32]().
- `redolist`: Stack of undone states available for redo [src/document.h:33]().

Sources: [src/document.h:1-33]()

### Image Management

Images are stored in a global `imagelist` within the `System` singleton [src/system.h:18](). Cells reference these images via pointers [src/text.h:3](). During saving in `Document::SaveDB`, the document performs reference counting via `RefreshImageRefCount` to only persist images actually in use [src/document.h:174-185]().

Sources: [src/system.h:18-18](), [src/text.h:3-3](), [src/document.h:174-185]()

---

# Page: Grid and Cell Architecture

# Grid and Cell Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/evaluator.h
- src/grid.h
- src/text.h

</details>



## Purpose and Scope

This document describes the recursive Grid and Cell structures that form the core hierarchical data model of TreeSheets. These structures enable the nested, tree-like organization of data where each cell can contain both text and a sub-grid of more cells.

For information about text styling and formatting, see [Text and Formatting (3.2)](). For details on the formula evaluation system, see [Evaluation System (3.3)](). For the complete rendering pipeline, see [Rendering Pipeline (3.5)]().

## Overview: Recursive Containment Architecture

TreeSheets implements its hierarchical data structure through a recursive relationship between `Grid` and `Cell` objects. A `Cell` can contain a `Grid`, which in turn contains more `Cell` objects, creating an arbitrarily deep tree structure.

The following diagram illustrates the relationship between code entities and the logical hierarchy:

```mermaid
graph TB
    Cell1["Cell (parent cell)<br/>[src/cell.h:22]"]
    Grid1["Grid (xs=3, ys=2)<br/>[src/grid.h:1]"]
    Cell2["Cell[0,0]"]
    Cell3["Cell[1,0]"]
    Cell4["Cell[2,0]"]
    Cell5["Cell[0,1]"]
    Cell6["Cell[1,1]"]
    Cell7["Cell[2,1]"]
    Grid2["Grid (nested)"]
    Cell8["Cell[0,0]"]
    Cell9["Cell[0,1]"]
    
    Cell1 -->|"grid pointer"| Grid1
    Grid1 -->|"cells[0]"| Cell2
    Grid1 -->|"cells[1]"| Cell3
    Grid1 -->|"cells[2]"| Cell4
    Grid1 -->|"cells[3]"| Cell5
    Grid1 -->|"cells[4]"| Cell6
    Grid1 -->|"cells[5]"| Cell7
    Grid1 -.->|"cell pointer<br/>(back-reference)"| Cell1
    
    Cell6 -->|"grid pointer"| Grid2
    Grid2 -->|"cells[0]"| Cell8
    Grid2 -->|"cells[1]"| Cell9
    Grid2 -.->|"cell pointer"| Cell6
    
    Cell2 -->|"parent pointer"| Cell1
    Cell6 -->|"parent pointer"| Cell1
    Cell8 -->|"parent pointer"| Cell6
```

**Sources:** [src/grid.h:1-70](), [src/cell.h:22-54]()

## Grid Structure

The `Grid` struct is a container that organizes cells in a 2D rectangular array. It provides layout, rendering, and manipulation capabilities for the contained cells.

### Core Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `cell` | `Cell*` | Back-pointer to the owning cell [src/grid.h:3]() |
| `cells` | `vector<unique_ptr<Cell>>` | Managed collection of cell objects [src/grid.h:5]() |
| `xs`, `ys` | `int` | Grid dimensions (columns, rows) [src/grid.h:9-10]() |
| `colwidths` | `vector<int>` | Width of each column in pixels [src/grid.h:7]() |
| `bordercolor` | `int` | Border color (default `g_bordercolor_default`) [src/grid.h:15]() |
| `user_grid_outer_spacing` | `int` | User-configurable outer spacing [src/grid.h:13]() |
| `folded` | `bool` | Whether the grid is collapsed/folded [src/grid.h:18]() |
| `horiz` | `bool` | Orientation hint (true if wider than tall) [src/grid.h:16]() |

**Sources:** [src/grid.h:1-18]()

### Cell Indexing and Access

Grids store cells in a **row-major** flat vector of unique pointers but provide coordinate-based access through the `C(x, y)` function:

```mermaid
graph LR
    subgraph "Logical View (3x2 grid)"
        C00["C(0,0)"]
        C10["C(1,0)"]
        C20["C(2,0)"]
        C01["C(0,1)"]
        C11["C(1,1)"]
        C21["C(2,1)"]
    end
    
    subgraph "Physical Memory Layout (vector&lt;unique_ptr&lt;Cell&gt;&gt; cells)"
        A0["cells[0]"]
        A1["cells[1]"]
        A2["cells[2]"]
        A3["cells[3]"]
        A4["cells[4]"]
        A5["cells[5]"]
    end
    
    C00 -.->|"x + y*xs = 0 + 0*3 = 0"| A0
    C10 -.->|"x + y*xs = 1 + 0*3 = 1"| A1
    C20 -.->|"x + y*xs = 2 + 0*3 = 2"| A2
    C01 -.->|"x + y*xs = 0 + 1*3 = 3"| A3
    C11 -.->|"x + y*xs = 1 + 1*3 = 4"| A4
    C21 -.->|"x + y*xs = 2 + 1*3 = 5"| A5
```

The `C(x, y)` accessor performs bounds checking and returns a reference to the `unique_ptr<Cell>` or a raw pointer for the `const` version:

```cpp
unique_ptr<Cell> &C(int x, int y) {
    ASSERT(x >= 0 && y >= 0 && x < xs && y < ys);
    return cells[x + y * xs];
}
```

**Sources:** [src/grid.h:20-28]()

### Grid Iteration Macros

The codebase provides several iteration macros for traversing grids efficiently using C++ scoping tricks:

| Macro | Iteration Order | Use Case |
|-------|----------------|----------|
| `foreachcell(c)` | Row-major (left-to-right, top-to-bottom) | Standard mutation traversal [src/grid.h:30-34]() |
| `foreachcellconst(c)` | Row-major (const) | Read-only traversal [src/grid.h:36-40]() |
| `foreachcellrev(c)` | Reverse row-major | Deletion or bottom-up operations [src/grid.h:42-46]() |
| `foreachcellcolumn(c)` | Column-major (top-to-bottom, left-to-right) | Vertical processing [src/grid.h:51-55]() |
| `foreachcellinsel(c, s)` | Within selection bounds | Operating on selections [src/grid.h:56-60]() |
| `foreachcellingrid(c, g)` | Within specific grid pointer | Processing external grids [src/grid.h:66-70]() |

**Sources:** [src/grid.h:30-70]()

### Grid Construction and Initialization

Grids are allocated with a specific size and linked to a parent cell. The `vector` of cells is pre-sized [src/grid.h:72-73]().

```cpp
Grid(int _xs, int _ys, Cell *_c = nullptr)
    : xs(_xs), ys(_ys), cell(_c), cells(_xs * _ys) {
    InitColWidths();
    SetOrient();
}
```

The `InitCells()` method populates the `unique_ptr` vector with newly created `Cell` instances [src/grid.h:78-80]().

```cpp
void InitCells(Cell *clonestylefrom = nullptr) {
    foreachcell(c) c = make_unique<Cell>(cell, clonestylefrom);
}
```

**Sources:** [src/grid.h:72-80]()

## Cell Structure

The `Cell` struct represents individual editable units. Each cell contains a `Text` object and can optionally own a nested `Grid`.

### Cell Composition

```mermaid
graph TB
    Cell["Cell [src/cell.h:22]"]
    Text["Text (text content) [src/text.h:1]"]
    Grid["Grid (optional nested grid) [src/grid.h:1]"]
    Parent["Cell* parent [src/cell.h:23]"]
    Layout["Layout Data (sx, sy, ox, oy, etc.) [src/cell.h:24-32]"]
    Style["Style Data (cellcolor, drawstyle) [src/cell.h:36-41]"]
    Type["celltype (CT_DATA, CT_CODE, etc.) [src/cell.h:33]"]
    
    Cell --> Text
    Cell -->|"owns via Grid*"| Grid
    Cell --> Parent
    Cell --> Layout
    Cell --> Style
    Cell --> Type
```

**Sources:** [src/cell.h:22-42]()

### Core Cell Members

| Member | Type | Purpose |
|--------|------|---------|
| `parent` | `Cell*` | Pointer to parent cell (null for root) [src/cell.h:23]() |
| `text` | `Text` | Text content and styling (embedded object) [src/cell.h:34]() |
| `grid` | `shared_ptr<Grid>` | Nested grid pointer [src/cell.h:35]() |
| `celltype` | `int` | Cell evaluation type (see Cell Types) [src/cell.h:33]() |
| `cellcolor` | `uint` | Background color [src/cell.h:36]() |
| `drawstyle` | `wxUint8` | Visual style (`DS_GRID`, `DS_BLOBSHIER`, `DS_BLOBLINE`) [src/cell.h:41]() |
| `sx`, `sy` | `int` | Cached width and height [src/cell.h:24-25]() |
| `ox`, `oy` | `int` | Cached x and y offset within parent grid [src/cell.h:26-27]() |
| `verticaltextandgrid` | `bool` | Orientation of content stack [src/cell.h:40]() |

**Sources:** [src/cell.h:22-42]()

### Cell Types

The `celltype` member determines evaluation logic and visual color overrides:

| Constant | Value | Purpose | Visual Color |
|----------|-------|---------|--------------|
| `CT_DATA` | 0 | Standard content | `cellcolor` [src/cell.h:144]() |
| `CT_CODE` | 1 | Formula/Operation | `0x8080FF` [src/cell.h:143]() |
| `CT_VARD` | 2 | Variable Assign | `0xFF8080` [src/cell.h:139]() |
| `CT_VARU` | 4 | Variable Read | `0xFFA0A0` [src/cell.h:140]() |
| `CT_VIEWH`| 3 | Horizontal View | `0x80FF80` [src/cell.h:141-142]() |
| `CT_VIEWV`| 5 | Vertical View | `0x80FF80` [src/cell.h:141-142]() |

**Sources:** [src/cell.h:9](), [src/cell.h:138-145]()

### Cell Utility Methods

Key methods for checking cell state and content:

| Method | Returns | Purpose |
|--------|---------|---------|
| `HasText()` | `bool` | Checks if `text.t` is non-empty [src/cell.h:63]() |
| `HasContent()` | `bool` | Checks for text, image, or grid [src/cell.h:67]() |
| `GridShown(doc)` | `bool` | Whether grid is visible (not folded) [src/cell.h:68-70]() |
| `EstimatedMemoryUse()`| `size_t` | Recursive memory estimation [src/cell.h:84-86]() |

**Sources:** [src/cell.h:63-86]()

## Memory Management

### Ownership Model

1. **Grid owns its Cells**: The `Grid::cells` vector contains `unique_ptr<Cell>`, ensuring automatic cleanup when a grid is destroyed [src/grid.h:5]().
2. **Cell owns its Grid**: The `Cell` owns its nested `shared_ptr<Grid> grid` [src/cell.h:35]().
3. **Recursive Cleanup**: The use of `unique_ptr` and `shared_ptr` triggers a cascade of deletions through the entire hierarchy when a root or branch is removed.

**Sources:** [src/grid.h:5](), [src/cell.h:35]()

### Deep Cloning

The architecture supports deep cloning of hierarchies:

- **`Grid::Clone(const shared_ptr<Grid> &g)`**: Mutates `g` to be a copy of the current grid, recursively cloning every cell [src/grid.h:92-98]().
- **`Grid::CloneSel(const Selection &sel)`**: Creates a new `Cell` containing a grid that is a copy of the selected sub-region [src/grid.h:100-105]().

**Sources:** [src/grid.h:92-105]()

## Layout and Rendering Pipeline

### Layout Calculation (`Grid::Layout`)

The layout process is recursive and bottom-up:

1. Calls `Cell::LazyLayout` for every child [src/grid.h:124]().
2. Determines the minimum size required for each column (`xa[x]`) and row (`ya[y]`) [src/grid.h:126-127]().
3. Calculates total grid dimensions including `view_margin`, `view_grid_outer_spacing`, and `g_line_width` [src/grid.h:133-138]().
4. Positions every cell by setting its `ox` and `oy` offsets [src/grid.h:146-147]().

**Sources:** [src/grid.h:118-162]()

### Cell Rendering (`Cell::Render`)

1. **Color Resolution**: Determines the `actualcellcolor` based on `celltype` and search state [src/cell.h:138-158]().
2. **Background**: Draws the rectangle or rounded "blob" depending on `drawstyle` [src/cell.h:160-181]().
3. **Text/Image**: Invokes `text.Render()` to draw the cell's header content [src/cell.h:184]().
4. **Recursion**: If the grid is shown, calls `grid->Render()` to draw child cells [src/cell.h:186]().

**Sources:** [src/cell.h:135-186](), [src/grid.h:164-180]()

---

# Page: Text and Formatting

# Text and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/evaluator.h
- src/grid.h
- src/text.h

</details>



## Purpose and Scope

This document covers the text content and formatting system in TreeSheets, including the `Text` data structure, styled text support (bold, italic, underline, strikethrough), font management, text sizing, color system, layout calculations, and rendering. For information about the broader cell and grid architecture that contains text, see Grid and Cell Architecture. For details on text selection and cursor management, see Selection System. For the rendering pipeline that coordinates text drawing, see Rendering Pipeline.

## Text Data Structure

The `Text` struct [src/text.h:1-253]() serves as the fundamental container for styled text content in TreeSheets. Each `Text` instance is owned by exactly one `Cell` [src/cell.h:34]() and contains the actual text string plus all formatting metadata.

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `cell` | `Cell*` | Back-pointer to owning cell [src/text.h:2]() |
| `image` | `Image*` | Optional image displayed alongside text [src/text.h:3]() |
| `t` | `wxString` | The actual text content (UTF-16 encoded) [src/text.h:4]() |
| `relsize` | `int` | Relative font size offset from default [src/text.h:5]() |
| `stylebits` | `int` | Bit flags for bold/italic/underline/strikethrough/fixed [src/text.h:6]() |
| `extent` | `int` | Cached layout extent for rendering [src/text.h:7]() |
| `lastedit` | `wxDateTime` | Timestamp of last modification [src/text.h:8]() |
| `filtered` | `bool` | Whether cell is filtered out by search [src/text.h:9]() |

**Data Association Diagram**
```mermaid
graph TB
    Cell["Cell (src/cell.h)"]
    Text["Text (src/text.h)"]
    wxString["wxString t (UTF-16 text)"]
    Image["Image* (shared resource)"]
    
    Cell -->|"owns"| Text
    Text -->|"contains"| wxString
    Text -->|"references"| Image
    Text -->|"back-pointer"| Cell
    
    Text -->|"stores"| relsize["int relsize (font size offset)"]
    Text -->|"stores"| stylebits["int stylebits (formatting flags)"]
    Text -->|"stores"| lastedit["wxDateTime lastedit (modification time)"]
    Text -->|"stores"| filtered["bool filtered (search state)"]
```
Sources: [src/text.h:1-13](), [src/cell.h:34]()

The `Text::WasEdited()` method [src/text.h:11]() updates the `lastedit` timestamp whenever text content changes, enabling time-based operations and undo tracking.

## Style Bits and Rich Formatting

TreeSheets supports five distinct text styles encoded as bit flags in the `stylebits` field [src/text.h:6](). These flags are defined as constants and can be combined using bitwise OR operations.

### Style Bit Constants

| Constant | Value | Visual Effect |
|----------|-------|---------------|
| `STYLE_BOLD` | 1 | Bold weight text [src/main.cpp:268]() |
| `STYLE_ITALIC` | 2 | Italic/oblique text [src/main.cpp:269]() |
| `STYLE_FIXED` | 4 | Fixed-width/monospace font [src/main.cpp:270]() |
| `STYLE_UNDERLINE` | 8 | Underlined text [src/main.cpp:271]() |
| `STYLE_STRIKETHRU` | 16 | Strikethrough text [src/main.cpp:272]() |

**Formatting Data Flow**
```mermaid
graph LR
    subgraph "Style Bits Storage"
        stylebits["stylebits (src/text.h)"]
    end
    
    subgraph "Bit Flags"
        bit0["STYLE_BOLD (src/main.cpp)"]
        bit1["STYLE_ITALIC (src/main.cpp)"]
        bit2["STYLE_FIXED (src/main.cpp)"]
        bit3["STYLE_UNDERLINE (src/main.cpp)"]
        bit4["STYLE_STRIKETHRU (src/main.cpp)"]
    end
    
    subgraph "Font Selection"
        PickFont["Document::PickFont()"]
    end
    
    subgraph "Rendering"
        wxFont["wxFont object"]
        dc["wxDC::DrawText()"]
    end
    
    stylebits --> bit0
    stylebits --> bit1
    stylebits --> bit2
    stylebits --> bit3
    stylebits --> bit4
    
    bit0 --> PickFont
    bit1 --> PickFont
    bit2 --> PickFont
    
    PickFont --> wxFont
    wxFont --> dc
    
    bit3 --> dc
    bit4 --> dc
```
Sources: [src/text.h:6](), [src/main.cpp:268-272](), [src/cell.h:89-90](), [src/cell.h:182-186]()

### Applying Styles

The style bits are toggled via commands that modify the `Text::stylebits` field. The `Cell::Layout` method [src/cell.h:88-133]() and `Text::Render` method [src/text.h:187-252]() consume these bits to configure the `wxDC` (Device Context) for drawing.

### HTML Export Style Mapping

During HTML export, styles are converted to CSS properties via the `format` parameter in `Text::ToText` [src/text.h:68-85](). The `Text::htmlify` method [src/text.h:55-66]() escapes special characters like `&`, `<`, and `>`. Images are embedded as base64 data [src/text.h:74-76]() or linked via hash-based filenames [src/text.h:80-82]().

Sources: [src/text.h:55-85](), [src/main.cpp:268-272]()

## Font Management and Sizing

TreeSheets uses a relative font sizing system where each cell's text can be sized independently while maintaining proportional relationships during zoom operations.

### Relative Size System

The `relsize` field [src/text.h:5]() stores a signed integer offset from the default text size. The default size is defined by `g_deftextsize` [src/main.cpp:35]().

**Font Sizing Logic**
```mermaid
graph TB
    subgraph "Size Calculation"
        g_deftextsize["g_deftextsize (Default) (src/main.cpp)"]
        relsize["relsize (src/text.h)"]
        
        actual["Actual Font Size = g_deftextsize + relsize"]
    end
    
    subgraph "Zoom Operations"
        RelSize["Text::RelSize(dir, zoomdepth) (src/text.h)"]
    end
    
    subgraph "Font Selection"
        PickFont["Document::PickFont(dc, depth, relsize, stylebits)"]
        wxFont["wxFont object"]
    end
    
    g_deftextsize --> actual
    relsize --> actual
    
    actual --> PickFont
    RelSize --> relsize
    
    PickFont --> wxFont
```
Sources: [src/text.h:88-91](), [src/main.cpp:35-37](), [src/cell.h:89-90]()

### Font Size Adjustment

The `Text::RelSize()` method [src/text.h:88-91]() adjusts relative size with zoom depth awareness, ensuring text remains within readable bounds defined by `g_mintextsize()` and `g_maxtextsize()` [src/main.cpp:36-37]().

### Font Picking and Caching

The `Document::PickFont()` method (called in [src/cell.h:90]() and [src/text.h:192]()) selects the appropriate font based on hierarchy depth, the `relsize` offset, and the `stylebits` flags. It returns `true` if the text should be rendered in "tiny" mode (simplified representation) [src/cell.h:89-90]().

## Color System

TreeSheets supports three independent color properties that control the visual appearance of cells and text.

### Color Properties

| Property | Scope | Default | Location |
|----------|-------|---------|----------|
| `cellcolor` | Cell background | `g_cellcolor_default` (0xFFFFFFU) | [src/cell.h:36](), [src/main.cpp:20]() |
| `textcolor` | Text foreground | `g_textcolor_default` (0x000000U) | [src/cell.h:38](), [src/main.cpp:21]() |
| `bordercolor` | Grid borders | `g_bordercolor_default` (0xA0A0A0) | [src/grid.h:15](), [src/main.cpp:19]() |

Colors are stored as unsigned integers representing RGB values. A global palette `celltextcolors` provides standard colors [src/main.cpp:23-30]().

### Cell Type Color Overrides

During rendering, `Cell::Render()` [src/cell.h:135-186]() overrides the background color based on `celltype` [src/cell.h:138-145]():
- **CT_VARD** (Variable Assign): `0xFF8080` [src/cell.h:139]()
- **CT_VARU** (Variable Read): `0xFFA0A0` [src/cell.h:140]()
- **CT_VIEWH/CT_VIEWV** (Views): `0x80FF80` [src/cell.h:141-142]()
- **CT_CODE** (Operations): `0x8080FF` [src/cell.h:143]()

Sources: [src/cell.h:135-186](), [src/main.cpp:19-30]()

## Text Layout and Wrapping

TreeSheets implements intelligent text wrapping that respects word boundaries and adapts to column width constraints.

### Line Breaking Algorithm

The `Text::GetLine()` method [src/text.h:131-157]() extracts a single line of text that fits within `maxcolwidth`. It uses `IsWord()` [src/text.h:93-95]() to identify valid break points.

**Line Wrapping Logic**
```mermaid
graph TD
    Start["GetLine(i, maxcolwidth) (src/text.h)"]
    CheckShort["length - i <= maxcolwidth?"]
    
    FindBreak["Search backwards from maxcolwidth for non-word character"]
    SplitWord["Split long word at maxcolwidth boundary"]
    
    GetLinePart["GetLinePart(i, breakpos, limitpos) (src/text.h)"]
    Return["Return line substring"]
    
    Start --> CheckShort
    CheckShort -->|"Yes"| Return
    CheckShort -->|"No"| FindBreak
    
    FindBreak -->|"Found break"| GetLinePart
    FindBreak -->|"No break found"| SplitWord
    SplitWord --> GetLinePart
    
    GetLinePart --> Return
```
Sources: [src/text.h:131-157](), [src/text.h:97-129]()

### Text Size Calculation

The `Text::TextSize()` method [src/text.h:159-179]() calculates the total dimensions needed to render wrapped text by iterating through lines generated by `GetLine` and measuring them using `dc.GetTextExtent` [src/text.h:172]().

## Text Rendering Pipeline

Text rendering occurs in multiple stages, coordinating between the `Text`, `Cell`, and `Document` systems.

### Rendering Flow

1. **Layout Phase:** `Cell::Layout` [src/cell.h:88-133]() calls `Text::TextSize` [src/cell.h:102]() to determine the required space.
2. **Render Phase:** `Cell::Render` [src/cell.h:135-186]() calculates colors and then calls `Text::Render` [src/cell.h:184]().
3. **Drawing Phase:** `Text::Render` [src/text.h:187-252]() selects the font, handles images [src/text.h:203](), and draws the text lines using `dc.DrawText` [src/text.h:243]().

### Tiny Mode Rendering

When cells are too small to render legible text, the system enters "tiny" mode. In this mode, `Text::Render` draws simplified horizontal lines representing the text structure [src/text.h:200-232](), significantly improving performance for large documents.

Sources: [src/cell.h:88-133](), [src/cell.h:135-186](), [src/text.h:187-252]()

## Numeric Text Support

The `Text` class provides helper methods for treating text content as numbers, primarily used by the formula evaluation engine.

- **`GetNum()`**: Parses the string content into a double using a `wstringstream` [src/text.h:25-30]().
- **`SetNum(double d)`**: Formats a double into the string content with precision management, adding `0.00000000005` for rounding and stripping trailing zeros/dots [src/text.h:32-53]().

Sources: [src/text.h:25-53]()

## Image Management in Text

Text objects can optionally reference an `Image` [src/text.h:3]().
- **`DisplayImage()`**: Returns the bitmap to be displayed. If the parent cell's grid is folded, it returns the global `foldicon` [src/text.h:15-18]().
- **Rendering**: Images are drawn at the start of the text block in `Text::Render` [src/text.h:203-206](). The size is retrieved via `treesheets::System::ImageSize` [src/cell.h:93]().

Sources: [src/text.h:15-18](), [src/text.h:187-206](), [src/cell.h:93]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/examples/complex_eval.cts
- src/cell.h
- src/evaluator.h
- src/grid.h
- src/text.h

</details>



## Purpose and Scope

The Evaluation System provides a formula evaluation engine that allows cells in TreeSheets to contain operations, variables, and computed values. This system transforms grids from static data containers into executable computation environments where cells can reference variables, perform arithmetic operations, and transform data structures.

For information about the core data structures that evaluation operates on, see [3.1 Grid and Cell Architecture](). For details on how text is stored and manipulated, see [3.2 Text and Formatting]().

**Sources:** [src/evaluator.h:1-115](), [src/cell.h:1-9](), [src/grid.h:1-116]()

---

## Cell Types

The evaluation system distinguishes six cell types that determine how a cell's content is interpreted during evaluation. These are defined as an enum in `cell.h` [src/cell.h:9]().

| Cell Type | Constant | Description | Visual Color |
|-----------|----------|-------------|--------------|
| Data | `CT_DATA` | Static data or literal value | Default (white/background) |
| Operation | `CT_CODE` | Executable operation (e.g., `+`, `-`, `sum`) | Blue (0x8080FF) |
| Variable Assign | `CT_VARD` | Assigns accumulator value to variable | Red (0xFF8080) |
| Variable Read | `CT_VARU` | Reads variable value | Light Red (0xFFA0A0) |
| Horizontal View | `CT_VIEWH` | Passes through data horizontally | Green (0x80FF80) |
| Vertical View | `CT_VIEWV` | Passes through data vertically | Green (0x80FF80) |

The cell type is stored in `Cell::celltype` [src/cell.h:33]() and determines the rendering color in `Cell::Render` [src/cell.h:138-145]() as well as the evaluation behavior.

**Sources:** [src/cell.h:1-9](), [src/cell.h:33](), [src/cell.h:138-145]()

---

## Evaluator Architecture

The `Evaluator` struct manages the evaluation context, including the operation registry and variable scope.

Title: Evaluator Core Components
```mermaid
graph TB
    subgraph "Evaluator_Structure"
        ["Evaluator"] --> ["ops_OperationMap"]
        ["Evaluator"] --> ["vars_VariableMap"]
        ["Evaluator"] --> ["vert_bool"]
    end
    
    subgraph "Operation_Registry"
        ["ops_OperationMap"] -- "maps to" --> ["Operation_Base"]
        ["Operation_Base"] --> ["OPNN_Binary"]
        ["Operation_Base"] --> ["OPN_Unary"]
        ["Operation_Base"] --> ["OPT_Transform"]
        ["Operation_Base"] --> ["OPL_List"]
        ["Operation_Base"] --> ["OPG_Grid"]
    end
    
    subgraph "Execution_Interface"
        ["Evaluator"] --> ["Execute_Arity1"]
        ["Evaluator"] --> ["Execute_Arity2"]
        ["Execute_Arity1"] --> ["runn_runl_rung_runc"]
        ["Execute_Arity2"] --> ["runnn"]
    end
```

**Evaluator Components:**

The `Evaluator` struct [src/evaluator.h:22-27]() manages the evaluation context with three key components:

1. **ops**: `OperationMap` [src/evaluator.h:16]() (unordered map) from operation names (`wxString`) to `Operation` pointers [src/evaluator.h:23](). Populated during `Init()` [src/evaluator.h:49-72]() using helper macros like `OPNN` and `OPN`.
2. **vars**: `VariableMap` [src/evaluator.h:17]() (unordered map) from variable names to `Cell` values [src/evaluator.h:24](). Modified during evaluation via `Assign` [src/evaluator.h:93-96]().
3. **vert**: Boolean flag [src/evaluator.h:25]() indicating whether the current evaluation pass is vertical (top-to-bottom) or horizontal (left-to-right).

**Sources:** [src/evaluator.h:16-72](), [src/evaluator.h:93-96]()

---

## Operation Definitions

The `Operation` base class [src/evaluator.h:4-14]() defines virtual methods for different operation arities:

Title: Operation Dispatch Table
```mermaid
graph LR
    ["Operation"] --> ["run"]
    ["Operation"] --> ["runn_numeric_unary"]
    ["Operation"] --> ["runl_list_unary"]
    ["Operation"] --> ["rung_grid_mutate"]
    ["Operation"] --> ["runc_cell_transform"]
    ["Operation"] --> ["runnn_numeric_binary"]
```

Operations are registered with a string `args` field [src/evaluator.h:6]() that encodes parameter types:
- `"n"` - Single numeric argument (Unary)
- `"nn"` - Two numeric arguments (Binary)
- `"t"` - Text/transform operation
- `"c"` - Cell operation
- `"l"` - List/grid operation (expects 1D grid)
- `"g"` - Grid mutation operation
- `"nLL"` - Special case for `if` operation (numeric condition + 2 lazy branches) [src/evaluator.h:69]().

**Sources:** [src/evaluator.h:4-14](), [src/evaluator.h:33-72]()

---

## Evaluation Flow

The evaluation process is recursive, descending through the hierarchical grid structure. The engine dispatches execution based on the `args` signature of the identified operation.

### Execution Dispatch

The `Evaluator::Execute` methods handle the actual application of operations to cells and grids:

- **Unary Dispatch** [src/evaluator.h:112-163](): Handles operations like `inc` or `sum`. If applied to a grid, it may map the operation over subcells (for `"n"` or `"t"`) or process the grid as a whole (for `"l"` or `"g"`).
- **Binary Dispatch** [src/evaluator.h:165-195](): Handles operations like `+` or `*`. It supports grid-grid arithmetic (if dimensions match) and scalar-grid broadcasting (applying a single value to every cell in a grid).

### Evaluation Mechanics

1. **Variable Lookup**: `Evaluator::Lookup` [src/evaluator.h:82-85]() searches the `vars` map. If found, it returns a clone of the stored cell using `Cell::Clone`.
2. **Variable Assignment**: `Evaluator::Assign` [src/evaluator.h:93-96]() stores a value in the variable map. It supports **Destructuring Assignment** [src/evaluator.h:98-106]() if both the symbol and value are grids of matching dimensions.
3. **Type Inference**: `Evaluator::InferCellType` [src/evaluator.h:74-80]() checks if a text string matches a registered operation name in the `ops` map to automatically set a cell to `CT_CODE`.

**Sources:** [src/evaluator.h:74-195](), [src/grid.h:96]()

---

## Numeric Operations and Conversion

The system relies on converting between `wxString` and `double` for mathematical operations.

### Text Numeric Conversion

The `Text` class handles conversion via `GetNum` [src/text.h:25-30]() and `SetNum` [src/text.h:32-53](). 
- `GetNum` uses a `std::wstringstream` [src/text.h:26]() to parse the `wxString` into a double.
- `SetNum` formats a double into a string, enforcing a precision limit and stripping unnecessary trailing zeroes or decimal points [src/text.h:47-50]().

### Built-in Operations [src/evaluator.h:50-67]

Registered operations in `Evaluator::Init`:
- **Arithmetic**: `+`, `-`, `*`, `/` (with division by zero check [src/evaluator.h:53]()).
- **Comparison**: `<`, `>`, `<=`, `>=`, `=`, `==`, `!=`, `<>`.
- **Unary**: `inc` (increment), `dec` (decrement), `neg` (negate).
- **Special**: `graph` (calls `Cell::Graph` [src/evaluator.h:65]()), `sum` (calls `Grid::Sum` [src/evaluator.h:66]()), `transpose` (calls `Grid::Transpose` [src/evaluator.h:67]()).

**Sources:** [src/evaluator.h:50-67](), [src/text.h:25-53]()

---

## Variable System

Title: Variable Management Data Flow
```mermaid
graph TB
    subgraph "Variable_Storage"
        ["VariableMap_vars"] -- "stores" --> ["unique_ptr_Cell"]
    end
    
    subgraph "Assignment_Logic"
        ["Evaluator_Assign"] --> ["SetSymbol"]
        ["Evaluator_Assign"] --> ["DestructuringAssign"]
        ["DestructuringAssign"] -- "iterates" --> ["SetSymbol"]
    end
    
    subgraph "Retrieval_Logic"
        ["Evaluator_Lookup"] --> ["VariableMap_find"]
        ["VariableMap_find"] --> ["Cell_Clone"]
    end
    
    ["SetSymbol"] --> ["VariableMap_vars"]
```

### Destructuring Assignment

When `Evaluator::DestructuringAssign` [src/evaluator.h:98-106]() is called, it iterates through two grids (names and values). If their dimensions (`xs`, `ys`) match [src/evaluator.h:101](), it maps each name in the first grid to the corresponding value in the second grid, performing individual `SetSymbol` calls for each pair [src/evaluator.h:102-104]().

**Sources:** [src/evaluator.h:82-106](), [src/grid.h:1-23]()

---

# Page: Selection System

# Selection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/selection.h

</details>



## Purpose and Scope

The Selection System manages user selection state in TreeSheets, supporting two distinct modes: **grid-level selection** (selecting one or more cells in a grid) and **text-level selection** (cursor placement and text selection within a cell). This system coordinates with the `Grid`, `Cell`, and `Text` classes to enable navigation, editing, and visual feedback. It is primarily encapsulated in the `Selection` class [src/selection.h:1-14]().

**Sources:** [src/selection.h:1-14](), [src/grid.h:1-23]()

---

## Selection Modes

TreeSheets operates in one of two mutually exclusive selection modes at any given time. The mode determines how keyboard and mouse input is interpreted.

### Mode State Machine

```mermaid
stateDiagram-v2
    [*] --> GridMode: "Application Start"
    
    GridMode: "Grid Selection Mode"
    TextMode: "Text Edit Mode"
    
    GridMode --> TextMode: "EnterEdit() [src/selection.h:54]"
    TextMode --> GridMode: "ExitEdit() [src/selection.h:59]"
    
    note right of GridMode
        - "textedit = false"
        - "cursor = cursorend = 0"
        - "Cursor style: wxCURSOR_ARROW"
        - "Navigation moves between cells"
    end note
    
    note right of TextMode
        - "textedit = true"
        - "cursor/cursorend track position"
        - "Cursor style: wxCURSOR_IBEAM"
        - "Navigation moves within text"
    end note
```

**Sources:** [src/selection.h:11-14](), [src/selection.h:37-63]()

---

## Selection Class Structure

The `Selection` class encapsulates all selection state, including position, size, mode, and cursor information.

### Class Members Diagram

```mermaid
classDiagram
    class Selection {
        +shared_ptr~Grid~ grid
        +int x
        +int y
        +int xs
        +int ys
        +int cursor
        +int cursorend
        +int firstdx
        +int firstdy
        +bool textedit
        
        +GetCell() Cell*
        +GetFirst() Cell*
        +TextEdit() bool
        +EnterEdit(Document*, cursor, cursorend)
        +ExitEdit(Document*)
        +Thin() bool
        +IsAll() bool
        +Dir(Document*, ctrl, shift, dx, dy, ...)
        +Merge(Selection&, Selection&)
    }
    
    Selection --> "Grid" : "references [src/selection.h:2]"
    "Grid" --> "Cell" : "owns [src/grid.h:3]"
    "Cell" --> "Text" : "owns [src/cell.h:34]"
```

**Field Descriptions:**

| Field | Type | Purpose |
|-------|------|---------|
| `textedit` | `bool` | Flag indicating text edit mode [src/selection.h:11]() |
| `grid` | `shared_ptr<Grid>` | Pointer to the grid containing selection [src/selection.h:2]() |
| `x, y` | `int` | Top-left corner of selection in grid coordinates [src/selection.h:3-4]() |
| `xs, ys` | `int` | Width and height of selection (0 for thin selections) [src/selection.h:5-6]() |
| `cursor` | `int` | Text cursor start position (character index) [src/selection.h:7]() |
| `cursorend` | `int` | Text cursor end position (for text ranges) [src/selection.h:8]() |
| `firstdx, firstdy` | `int` | Direction tracking for shift-selection expansion [src/selection.h:9-10]() |

**Sources:** [src/selection.h:1-14](), [src/grid.h:1-10](), [src/cell.h:22-43]()

---

## Grid Selection vs Text Selection

### Grid Selection

Grid selection represents rectangular regions of cells within a grid. The selection is defined by `(x, y, xs, ys)` coordinates [src/selection.h:13-14]().

**Types of grid selections:**

1. **Single Cell Selection:** `xs == 1 && ys == 1` [src/selection.h:27]()
2. **Multi-Cell Selection:** `xs > 1 || ys > 1`
3. **Thin Selection (Insertion Point):** `xs == 0 || ys == 0` [src/selection.h:35]()

```mermaid
graph TD
    subgraph "Grid_Selection_Examples"
        A["Single Cell<br/>(x=2, y=1, xs=1, ys=1)"]
        B["Multi-Cell Range<br/>(x=1, y=0, xs=2, ys=3)"]
        C["Thin Horizontal<br/>(x=2, y=1, xs=1, ys=0)"]
        D["Thin Vertical<br/>(x=2, y=1, xs=0, ys=1)"]
    end
    
    A --> E["GetCell() returns Cell* [src/selection.h:27]"]
    B --> F["GetCell() returns nullptr [src/selection.h:27]"]
    C --> G["Thin() returns true [src/selection.h:35]"]
    D --> G
```

**Key methods:**

- `GetCell()` - Returns the single cell if `xs == 1 && ys == 1`, otherwise `nullptr` [src/selection.h:27]()
- `GetFirst()` - Returns the first cell in selection range [src/selection.h:28]()
- `Thin()` - Returns `true` if `!(xs * ys)` (zero area) [src/selection.h:35]()
- `IsAll()` - Returns `true` if selection covers entire grid [src/selection.h:36]()

**Sources:** [src/selection.h:27-38]()

### Text Selection

When in text edit mode (`textedit == true`), the `cursor` and `cursorend` fields define text selection within a single cell [src/selection.h:49-58](). Character indices range from `0` to `text.t.Len()` [src/selection.h:110]().

**Text selection types:**

1. **Cursor Position:** `cursor == cursorend` (insertion point)
2. **Text Range:** `cursor != cursorend` (highlighted text)

**Key text operations:**

- `MaxCursor()` - Returns maximum cursor position (text length) [src/selection.h:110]()
- `IsWordSep()` - Identifies word boundaries for jumping/selection [src/selection.h:112-116]()
- `CharType()` - Categorizes characters (space, separator, char) for navigation [src/selection.h:118-122]()

**Sources:** [src/selection.h:49-63](), [src/selection.h:110-122]()

---

## Selection Navigation

Navigation operations move the selection within and between grids, with behavior depending on current mode and modifier keys.

### Navigation Logic (Dir function)

The `Dir()` method implements navigation logic with parameters [src/selection.h:124-125]():

| Parameter | Purpose |
|-----------|---------|
| `ctrl` | Enable cell movement (Grid Mode) or word jumping (Text Mode) [src/selection.h:126, 140]() |
| `shift` | Extend selection instead of moving [src/selection.h:165, 170]() |
| `dx, dy` | Direction vector (-1, 0, or 1) [src/selection.h:124]() |
| `v, vs, ovs` | References to x/y and xs/ys for modification [src/selection.h:124]() |

```mermaid
graph TD
    Start["Dir(doc, ctrl, shift, dx, dy, ...) [src/selection.h:124]"]
    
    Start --> CheckCtrl{ctrl pressed?}
    
    CheckCtrl -->|Yes, !textedit| MoveCell["Move cell contents<br/>grid->Move(dx, dy, sel) [src/selection.h:129]"]
    CheckCtrl -->|Yes, textedit| WordJump["Jump by word<br/>Use CharType() logic [src/selection.h:151]"]
    
    CheckCtrl -->|No| CheckShift{shift pressed?}
    
    CheckShift -->|Yes, textedit| ExpandText["Extend text selection<br/>Adjust cursor/cursorend [src/selection.h:173]"]
    CheckShift -->|Yes, !textedit| ExpandGrid["Extend grid selection<br/>Adjust (xs,ys) [src/selection.h:185]"]
```

**Key Behaviors:**
1. **Ctrl + Grid Mode:** Moves the actual cell data within the grid using `Grid::Move` [src/selection.h:129]().
2. **Ctrl + Text Mode:** Iterates through characters using `CharType` to find the next word boundary [src/selection.h:143-164]().
3. **Shift + Grid Mode:** Adjusts `xs` or `ys` relative to `firstdx/firstdy` to expand the selection rectangle [src/selection.h:180-201]().

**Sources:** [src/selection.h:124-201]()

---

## Selection Manipulation

### Merging Selections

The `Merge()` method combines two selections, handling cases where they span different grids or hierarchy levels [src/selection.h:74-108]().

```mermaid
graph TD
    Start["Merge(a, b) [src/selection.h:74]"]
    Start --> SameGrid{a.grid == b.grid?}
    
    SameGrid -->|Yes| CheckCell{Same cell?}
    CheckCell -->|Yes| TextMerge["Merge text selections:<br/>cursor = min(a.cursor, b.cursor)<br/>cursorend = max(a.cursorend, b.cursorend) [src/selection.h:83]"]
    CheckCell -->|No| RectMerge["Merge rectangles:<br/>x = min(a.x, b.x)<br/>xs = abs(a.x - b.x) + 1 [src/selection.h:104]"]
    
    SameGrid -->|No| DiffDepth["Find common ancestor:<br/>Walk up parent chain [src/selection.h:95-98]"]
    DiffDepth --> RecurseMerge["Recursively merge at<br/>common ancestor level [src/selection.h:100]"]
```

**Sources:** [src/selection.h:74-108]()

### Grid-Selection Cloning

The `Grid::CloneSel` method allows extracting a sub-selection of a grid into a new `Cell` containing a `Grid` [src/grid.h:100-105]().

1. It creates a new `Cell` with a `Grid` of size `sel.xs` by `sel.ys` [src/grid.h:101]().
2. It iterates through the selection using `foreachcellinsel(c, sel)` [src/grid.h:56-60]().
3. It clones each cell and copies column widths [src/grid.h:102-103]().

**Sources:** [src/grid.h:56-60](), [src/grid.h:100-105]()

---

## Selection Iteration

The `Grid` structure provides specific macros to iterate over cells within a `Selection` object.

| Macro | Purpose | Implementation |
|-------|---------|----------------|
| `foreachcellinsel(c, s)` | Iterate forward through selection | `for (int y = s.y; y < s.y + s.ys; y++) ...` [src/grid.h:56-60]() |
| `foreachcellinselrev(c, s)` | Iterate backward through selection | `for (int y = s.y + s.ys - 1; y >= s.y; y--) ...` [src/grid.h:61-65]() |

**Sources:** [src/grid.h:56-65]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/main.cpp
- src/system.h
- src/text.h

</details>



## Purpose and Scope

This document describes the rendering pipeline in TreeSheets, explaining how the hierarchical cell-grid structure is transformed from a data model into visual output. The pipeline consists of two main phases: **Layout** (calculating sizes and positions) and **Render** (drawing to the device context).

The process is managed primarily by the `Document` class [src/document.h:11](), which coordinates the recursive traversal of `Cell` [src/cell.h:22]() and `Grid` [src/grid.h:1]() objects.

## Rendering Pipeline Overview

The rendering pipeline is triggered whenever the document needs to be redrawn, typically via `TSCanvas::OnPaint`. The process flows through a hierarchical series of method calls that traverse the cell tree.

### High-Level Flow

The following diagram illustrates the execution flow from the initial paint event to the final leaf rendering calls.

```mermaid
graph TD
    Paint["TSCanvas::OnPaint"] --> Draw["Document::Draw()"]
    Draw --> Layout["Document::Layout(dc)"]
    Layout --> CalcScale["Calculate currentviewscale"]
    CalcScale --> Shift["Document::ShiftToCenter(dc)"]
    Shift --> Render["Document::Render(dc)"]
    Render --> DrawSel["Document::DrawSelect(dc)"]
    
    Layout --> WalkPath["Document::WalkPath(drawpath)"]
    WalkPath --> LazyLayout["currentdrawroot->LazyLayout()"]
    LazyLayout --> CalcHierarchy["Calculate hierarchysize"]
    
    Render --> Breadcrumbs["Draw parent breadcrumbs"]
    Breadcrumbs --> RenderRoot["currentdrawroot->Render()"]
    RenderRoot --> GridRender["Grid::Render()"]
    GridRender --> CellRender["Cell::Render()"]
    CellRender --> TextRender["Text::Render()"]
```

**Sources:** [src/document.h:11-46](), [src/document.h:31](), [src/grid.h:164-170](), [src/cell.h:135-186]()

### Method Call Hierarchy

The following diagram maps the natural language rendering stages to the specific class methods in the codebase.

```mermaid
graph TD
    subgraph "Document Level"
        DocDraw["Document::Draw()"]
        DocLayout["Document::Layout()"]
        DocRender["Document::Render()"]
        DocDrawSelect["Document::DrawSelect()"]
    end

    subgraph "Cell & Grid Entities"
        CellLazy["Cell::LazyLayout()"]
        CellLayout["Cell::Layout()"]
        GridLayout["Grid::Layout()"]
        CellRender["Cell::Render()"]
        GridRender["Grid::Render()"]
    end

    subgraph "Leaf Entities"
        TextSize["Text::TextSize()"]
        TextRender["Text::Render()"]
        ImgSize["System::ImageSize()"]
    end

    DocDraw --> DocLayout
    DocDraw --> DocRender
    DocDraw --> DocDrawSelect

    DocLayout --> CellLazy
    CellLazy --> CellLayout
    CellLayout --> GridLayout
    CellLayout --> TextSize
    CellLayout --> ImgSize

    DocRender --> CellRender
    CellRender --> GridRender
    CellRender --> TextRender
    GridRender --> CellRender
```

**Sources:** [src/cell.h:88-133](), [src/grid.h:118-162](), [src/grid.h:164-170](), [src/cell.h:135-186]()

## Layout Phase

The layout phase calculates the size (`sx`, `sy`) and relative position (`ox`, `oy`) of every cell.

### Document::Layout()

The `Document` orchestrates the process:
1.  **Zoom Resolution**: Determines the `currentdrawroot` [src/document.h:31]() based on the current zoom level stored in `drawpath` [src/document.h:34]().
2.  **Sizing**: Initiates `LazyLayout()` on the root cell or `currentdrawroot`.
3.  **Breadcrumbs**: Calculates `hierarchysize` [src/document.h:27]() to reserve space for parent cell text at the top of the view.
4.  **Bounds**: Sets `layoutxs` and `layoutys` [src/document.h:25-26]() for scrollbar and viewport calculations.

### Cell::Layout() Implementation

`Cell::Layout()` [src/cell.h:88-133]() determines dimensions by:
*   **Font Selection**: Calling `doc->PickFont()` [src/cell.h:90]() to check if the cell is "tiny" (too small to render text).
*   **Text Measurement**: Calling `text.TextSize()` [src/cell.h:102]() which calculates the extent of the string.
*   **Image Integration**: Calling `treesheets::System::ImageSize()` [src/cell.h:93]() if an image is present via `text.DisplayImage()` [src/text.h:15]().
*   **Recursive Grid Layout**: Calling `grid->Layout()` [src/cell.h:116]() if the cell contains a sub-grid and `GridShown(doc)` is true [src/cell.h:68]().

### Grid::Layout() Implementation

`Grid::Layout()` [src/grid.h:118-162]() organizes child cells:
*   Iterates through all cells using `foreachcell` [src/grid.h:123]().
*   Calculates maximum widths per column (`xa`) and heights per row (`ya`) [src/grid.h:126-127]().
*   Assigns relative offsets (`ox`, `oy`) to each child cell based on calculated row/column sizes [src/grid.h:146-147]().
*   Handles `view_margin` and `view_grid_outer_spacing` based on `tinyborder` status [src/grid.h:129-132]().

**Sources:** [src/cell.h:88-133](), [src/grid.h:118-162](), [src/document.h:11-46]()

## Render Phase

The render phase draws the visual content to the `wxDC` device context.

### Document::Render()

The `Document` rendering logic performs the following:
*   **Background**: Fills the canvas with the root cell's color via `Background()` [src/document.h:103]().
*   **Breadcrumbs**: Draws the text of parent cells (the "zoom path") in the reserved hierarchy area.
*   **Root Traversal**: Initiates the recursive draw by calling `currentdrawroot->Render()`.

### Cell::Render() Implementation

`Cell::Render()` [src/cell.h:135-197]() handles individual cell visuals:
*   **Color Logic**: Selects the `actualcellcolor` [src/cell.h:37]() based on `celltype` [src/cell.h:33](). `CT_CODE` is blueish (`0x8080FF`), `CT_VARD` is reddish (`0xFF8080`), and `CT_VARU` is a lighter red (`0xFFA0A0`) [src/cell.h:138-143]().
*   **Darkening**: If `sys->darkennonmatchingcells` is enabled and the cell is not in the search results, the color is darkened by 20% [src/cell.h:155-158]().
*   **Background Rendering**: Draws standard grids or blob styles (`DS_BLOBSHIER`, `DS_BLOBLINE`) [src/cell.h:14](). It uses standard rectangle drawing for grids [src/cell.h:161]() or `dc.DrawRoundedRectangle()` for blobs [src/cell.h:172-178]().
*   **Content**: Calls `text.Render()` [src/cell.h:184]() and `grid->Render()` [src/cell.h:186]() if the grid is shown.
*   **Notes**: Draws a visual indicator if the `note` field [src/cell.h:42]() is not empty.

### Grid::Render() Implementation

`Grid::Render()` [src/grid.h:164-263]() draws the grid structure:
*   **Grid Lines**: Draws lines using `dc.DrawLine()`. If `sys->fastrender` is enabled [src/system.h:83](), it may optimize line drawing [src/grid.h:172]().
*   **Culling**: Checks if a cell is within the visible viewport (comparing against `doc->scrollx` and `doc->maxx`) before calling its `Render()` method [src/grid.h:175]().
*   **Blob-Line Style**: If `drawstyle == DS_BLOBLINE`, it draws curved connector lines (splines) between the parent text and child cells.

**Sources:** [src/cell.h:135-197](), [src/grid.h:164-175](), [src/system.h:83]()

## Text and Image Rendering

Text rendering is handled by the `Text` struct [src/text.h:1](), which manages wrapping, styles, and "tiny" mode.

### Text::Render()

The `Text` rendering process handles:
*   **Images**: Draws images if associated with the text via `DisplayImage()` [src/text.h:15-18]().
*   **Tiny Mode**: If the cell is `tiny`, it draws simple gray lines to represent text greeking.
*   **Line Drawing**: Iterates through lines and draws them via `dc.DrawText()`. It handles word wrapping based on `maxcolwidth` [src/text.h:131-157]().

### Image Management

Images are drawn using the global `sys->imagelist` [src/system.h:18](). The `Cell` layout phase calculates image dimensions using `treesheets::System::ImageSize()` [src/cell.h:93](). Images are associated with `Text` objects via the `image` pointer [src/text.h:3]().

**Sources:** [src/cell.h:88-133](), [src/system.h:18](), [src/text.h:3](), [src/text.h:131-157]()

## Selection and Cursor

Selection is drawn after the main document render to ensure it appears on top.

```mermaid
graph TD
    subgraph "Selection Entities"
        DocDS["Document::DrawSelect()"]
        GridDS["Grid::DrawSelect()"]
        GridDC["Grid::DrawCursor()"]
        TextDC["Text::DrawCursor()"]
    end

    DocDS --> GridDS
    GridDS --> GridDC
    GridDC --> TextDC
```

*   **Grid Selection**: `Grid::DrawSelect()` draws a thick border around selected cells.
*   **Thin Selection**: If the selection is between cells, it draws a dashed line using `sys->pen_thinselect` [src/system.h:24]().
*   **Text Cursor**: The cursor is rendered using the color defined in `sys->cursorcolor` [src/system.h:63]().
*   **Blink Time**: The cursor blink interval is defined as `BLINK_TIME` (400ms) [src/main.cpp:16]().

**Sources:** [src/system.h:24](), [src/system.h:63](), [src/main.cpp:16]()

---

# Page: Layout Calculation

# Layout Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/main.cpp
- src/system.h
- src/text.h

</details>



## Purpose and Scope

This document details the layout calculation system in TreeSheets, which computes the size and position of all cells and grids before rendering. Layout calculation is a prerequisite step that determines the geometric properties (`sx`, `sy`, `ox`, `oy`) of every element in the document hierarchy. This page covers the algorithms, data structures, and optimization strategies used during layout.

For information about the actual drawing of computed layouts, see Rendering Pipeline. For the underlying data structures being laid out, see Grid and Cell Architecture. For text styling that affects layout, see Text and Formatting.

---

## Layout Process Overview

Layout calculation is a hierarchical process. The system traverses the cell tree to compute minimum required sizes based on content and then assigns absolute positions within parent containers.

The entry point is typically `Document::UpdateLayout()` which initiates recursive layout through the root cell [src/system.h:182]().

### Layout Invocation Flow

```mermaid
sequenceDiagram
    participant Document as "Document"
    participant Cell as "Cell (root)"
    participant Grid as "Grid"
    participant ChildCell as "Cell (child)"
    participant Text as "Text"
    
    Document->>Cell: "Layout(doc, dc, depth, maxcolwidth, forcetiny)"
    Cell->>Text: "TextSize(dc, sx, sy, tiny, leftoffset, maxcolwidth)"
    Text-->>Cell: "Returns text dimensions"
    
    alt Cell has Grid (GridShown)
        Cell->>Grid: "Layout(doc, dc, depth, sx, sy, startx, starty, forcetiny)"
        loop For each child cell
            Grid->>ChildCell: "LazyLayout(doc, dc, depth+1, colwidths[x], forcetiny)"
            ChildCell-->>Grid: "Updates sx, sy"
        end
        Grid->>Grid: "Calculate max widths/heights (xa, ya)"
        Grid->>Grid: "Assign positions (ox, oy)"
        Grid-->>Cell: "Returns tinyborder flag"
    end
    
    Cell->>Cell: "Add margins (g_margin_extra)"
    Cell-->>Document: "Layout complete"
```

**Sources:** [src/cell.h:88-133](), [src/grid.h:118-162](), [src/system.h:182]()

---

## Grid Layout Algorithm

The `Grid::Layout` method implements the core layout algorithm for tabular structures. It operates on a grid of cells and computes their collective size and individual positions.

### Grid::Layout Method Structure

```mermaid
graph TD
    Start["Grid::Layout(doc, dc, depth, sx, sy, startx, starty, forcetiny)"]
    Start --> Allocate["Allocate xa[xs] and ya[ys] vectors"]
    Allocate --> InitArrays["Initialize vectors to 0"]
    InitArrays --> SetTiny["Set tinyborder = true"]
    
    SetTiny --> LoopCells["Loop: foreachcell(c)"]
    LoopCells --> LazyLayout["c->LazyLayout(doc, dc, depth+1, colwidths[x], forcetiny)"]
    LazyLayout --> UpdateTiny["tinyborder = c->tiny && tinyborder"]
    UpdateTiny --> UpdateMax["xa[x] = max(xa[x], c->sx)<br/>ya[y] = max(ya[y], c->sy)"]
    UpdateMax --> LoopCells
    
    LoopCells --> CalcSpacing["Calculate view_grid_outer_spacing,<br/>view_margin, cell_margin"]
    CalcSpacing --> CalcTotal["sx = total_width + borders + margins<br/>sy = total_height + borders + margins"]
    CalcTotal --> AssignPos["Loop: foreachcell(c)<br/>Assign c->ox, c->oy"]
    AssignPos --> HandleBlobline["Handle DS_BLOBLINE centering"]
    HandleBlobline --> Return["Return tinyborder"]
```

**Sources:** [src/grid.h:118-162]()

### Key Layout Properties Computed

| Property | Location | Purpose |
| :--- | :--- | :--- |
| `xa[i]` | Local vector | Maximum width of column `i` [src/grid.h:126]() |
| `ya[i]` | Local vector | Maximum height of row `i` [src/grid.h:127]() |
| `tinyborder` | `Grid` member | Whether all cells in grid are tiny (affects border rendering) [src/grid.h:122]() |
| `view_grid_outer_spacing` | `Grid` member | Outer spacing (0 if tiny or not `DS_GRID`) [src/grid.h:129-130]() |
| `view_margin` | `Grid` member | Grid margin (0 if tiny or not `DS_GRID`) [src/grid.h:131]() |
| `cell_margin` | `Grid` member | Cell margin (0 if tiny, 0 if `DS_GRID`) [src/grid.h:132]() |
| `c->ox`, `c->oy` | `Cell` members | Cell position relative to document origin [src/grid.h:146-147]() |
| `c->sx`, `c->sy` | `Cell` members | Final cell size (may be expanded to match row/col max) [src/grid.h:153-154]() |

**Sources:** [src/grid.h:7-18](), [src/grid.h:118-162]()

### Grid Spacing Calculation

The grid computes various spacing values based on draw style and tiny flag:

```mermaid
graph LR
    Input["tinyborder, cell->drawstyle"]
    Input --> CheckStyle{"drawstyle == DS_GRID?"}
    
    CheckStyle -->|Yes| CheckTiny1{"tinyborder?"}
    CheckTiny1 -->|Yes| SetZero1["view_grid_outer_spacing = 0<br/>view_margin = 0"]
    CheckTiny1 -->|No| SetUser["view_grid_outer_spacing = user_grid_outer_spacing<br/>view_margin = g_grid_margin"]
    
    CheckStyle -->|No| SetZero2["view_grid_outer_spacing = 0<br/>view_margin = 0"]
    
    SetZero1 --> CalcCellMargin
    SetUser --> CalcCellMargin
    SetZero2 --> CalcCellMargin
    
    CalcCellMargin{"tinyborder?"}
    CalcCellMargin -->|Yes| CellZero["cell_margin = 0"]
    CalcCellMargin -->|No| CheckDS{"drawstyle == DS_GRID?"}
    CheckDS -->|Yes| CellZero2["cell_margin = 0"]
    CheckDS -->|No| CellVal["cell_margin = g_cell_margin"]
```

**Sources:** [src/grid.h:129-132]()

---

## Cell Layout Algorithm

The `Cell::Layout` method computes layout for individual cells, including text, images, and nested grids.

### Cell Layout Steps

```mermaid
graph TD
    Start["Cell::Layout(doc, dc, depth, maxcolwidth, forcetiny)"]
    Start --> DetermineTiny["Determine tiny flag:<br/>text.filtered && !grid || forcetiny || doc->PickFont()"]
    
    DetermineTiny --> CheckImage["Has text.DisplayImage()?"]
    CheckImage -->|Yes| GetImageSize["System::ImageSize(image, ixs, iys)"]
    CheckImage -->|No| SkipImage["ixs = iys = 0"]
    
    GetImageSize --> CheckText{"HasText()?"}
    SkipImage --> CheckText
    
    CheckText -->|No| NoText{"ixs && iys?"}
    NoText -->|No| DefaultSize["sx = sy = tiny ? 1 : dc.GetCharHeight()"]
    NoText -->|Yes| ImageOffset["leftoffset = dc.GetCharHeight()"]
    
    CheckText -->|Yes| CalcText["text.TextSize(dc, sx, sy, tiny, leftoffset, maxcolwidth)"]
    
    DefaultSize --> AddImage
    ImageOffset --> AddImage
    CalcText --> AddImage
    
    AddImage{"ixs && iys?"}
    AddImage -->|Yes| IncImage["sx += ixs + 2<br/>sy = max(iys + 2, sy)"]
    AddImage -->|No| SkipAddImg[" "]
    
    IncImage --> SetExtent["text.extent = sx + depth * dc.GetCharHeight()"]
    SkipAddImg --> SetExtent
    SetExtent --> StoreText["txs = sx<br/>tys = sy"]
    
    StoreText --> CheckGrid{"GridShown(doc)?"}
    CheckGrid -->|No| CheckTiny2
    CheckGrid -->|Yes| HasHeader{"HasHeader()?"}
    
    HasHeader -->|No| LayoutGridSimple["tiny = grid->Layout(doc, dc, depth, sx, sy, 0, 0, forcetiny)"]
    HasHeader -->|Yes| CheckVert{"verticaltextandgrid?"}
    
    CheckVert -->|Yes| LayoutVertical["grid->Layout(doc, dc, depth, sx, sy, leftoffset, sy, ...)"]
    CheckVert -->|No| LayoutHorizontal["grid->Layout(doc, dc, depth, sx, sy, sx, 0, ...)"]
    
    LayoutGridSimple --> CalcCenter
    LayoutVertical --> CalcCenter
    LayoutHorizontal --> CalcCenter
    
    CalcCenter["ycenteroff = !verticaltextandgrid ? (sy - tys) / 2 : 0"]
    CalcCenter --> CheckTiny2
    
    CheckTiny2{"!tiny?"}
    CheckTiny2 -->|Yes| AddMargins["sx += g_margin_extra * 2<br/>sy += g_margin_extra * 2"]
    CheckTiny2 -->|No| Done["Layout complete"]
    AddMargins --> Done
```

**Sources:** [src/cell.h:88-133]()

### Cell Size Properties

| Property | Type | Description |
| :--- | :--- | :--- |
| `sx`, `sy` | `int` | Total cell size including all content and margins [src/cell.h:24-25]() |
| `ox`, `oy` | `int` | Cell offset relative to document origin [src/cell.h:26-27]() |
| `txs`, `tys` | `int` | Text/Header portion size (excluding grid) [src/cell.h:31-32]() |
| `ycenteroff` | `int` | Vertical centering offset for horizontal text+grid layout [src/cell.h:30, 128]() |
| `tiny` | `bool` | Whether cell renders in minimal/tiny mode [src/cell.h:39, 89]() |

**Sources:** [src/cell.h:22-42]()

---

## Text Size Calculation

The `Text::TextSize` method computes the dimensions needed to render text, handling word wrapping based on column width constraints.

### Text Layout Algorithm

```mermaid
graph TD
    Start["Text::TextSize(dc, sx, sy, tiny, leftoffset, maxcolwidth)"]
    Start --> Init["sx = sy = 0<br/>i = 0"]
    
    Init --> Loop["Loop forever"]
    Loop --> GetLine["curl = GetLine(i, maxcolwidth)"]
    GetLine --> CheckLen{"curl.IsEmpty()?"}
    CheckLen -->|Yes| Done["Return"]
    
    CheckLen -->|No| CheckTiny{"tiny != 0?"}
    CheckTiny -->|Yes| TinySize["x = curl.Len()<br/>y = 1"]
    CheckTiny -->|No| Measure["dc.GetTextExtent(curl, &x, &y)"]
    
    TinySize --> Update
    Measure --> Update
    
    Update["sx = max(x, sx)<br/>sy += y<br/>leftoffset = y"]
    Update --> Loop
```

**Sources:** [src/text.h:159-179]()

### Line Breaking Algorithm

The `Text::GetLine` method splits text into lines that fit within `maxcolwidth`:

1.  **Fast path**: If entire text fits in one line, return it immediately [src/text.h:136-139]().
2.  **Last line**: If remaining text fits, return it via `GetLinePart` [src/text.h:140]().
3.  **Word boundary search**: Search backwards from `maxcolwidth` for non-word character [src/text.h:142-144]().
4.  **Fallback**: If no word boundary found (e.g., long URL), split at `maxcolwidth` [src/text.h:151]().

**Sources:** [src/text.h:131-157](), [src/text.h:93-129]()

---

## Position Calculation Details

Grid layout assigns positions (`ox`, `oy`) to cells based on accumulated widths/heights of preceding cells.

### Position Assignment Loop

The position calculation in `Grid::Layout` uses running totals:

```cpp
// [src/grid.h:139-140]
int cx = view_grid_outer_spacing + view_margin + g_line_width + cell_margin + startx;
int cy = view_grid_outer_spacing + view_margin + g_line_width + cell_margin + starty;

if (!cell->tiny) {
    cx += g_margin_extra; // [src/grid.h:142]
    cy += g_margin_extra; // [src/grid.h:143]
}

foreachcell(c) {
    c->ox = cx; // [src/grid.h:146]
    c->oy = cy; // [src/grid.h:147]
    
    // Centering logic for blob-line draw style
    if (c->drawstyle == DS_BLOBLINE && !c->grid) {
        c->ycenteroff = (ya[y] - c->sy) / 2; // [src/grid.h:150]
    }
    
    c->sx = xa[x]; // [src/grid.h:152]
    c->sy = ya[y]; // [src/grid.h:153]
    
    cx += xa[x] + g_line_width + cell_margin * 2; // [src/grid.h:154]
    
    if (x == xs - 1) { // New row logic [src/grid.h:155-160]
        cy += ya[y] + g_line_width + cell_margin * 2;
        cx = view_grid_outer_spacing + view_margin + g_line_width + cell_margin + startx;
        if (!cell->tiny) { cx += g_margin_extra; }
    }
}
```

**Sources:** [src/grid.h:139-160]()

---

## Draw Style Impact on Layout

The `drawstyle` property affects layout calculations significantly:

| Draw Style | Value | Layout Impact |
| :--- | :--- | :--- |
| `DS_GRID` | 0 | Standard grid with borders, uses `view_grid_outer_spacing` [src/grid.h:129-132]() |
| `DS_BLOBSHIER` | 1 | Rounded rectangle around entire cell hierarchy [src/cell.h:14, 171]() |
| `DS_BLOBLINE` | 2 | Lines connecting header to children, adds spacing [src/cell.h:14, 115, 120]() |

For `DS_BLOBLINE` with header text:
-   **Vertical layout**: Adds 4 pixels to `sy` before grid layout [src/cell.h:115]().
-   **Horizontal layout**: Adds 18 pixels to `sx` before grid layout [src/cell.h:120]().

**Sources:** [src/cell.h:14](), [src/cell.h:111-127](), [src/grid.h:129-132]()

---

## Zoom Path Handling

The layout is sensitive to the "zoom path". When a user zooms into a cell, that cell can be treated as the `currentdrawroot` [src/document.h:31]().

1.  **Grid Folding**: If a grid is folded, it is only shown if it is the `currentdrawroot` [src/cell.h:68-70]().
2.  **Relative Sizing**: `Text::RelSize` adjusts the relative font size based on `zoomdepth` [src/text.h:88-91]().
3.  **Tiny Detection**: `Cell::Layout` determines if a cell is "tiny" based on the current depth and relative size [src/cell.h:89-91]().

**Sources:** [src/document.h:31](), [src/cell.h:68-70](), [src/cell.h:88-91](), [src/text.h:88-91]()

---

# Page: Image Management

# Image Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/image.h
- src/main.cpp
- src/system.h

</details>



## Purpose and Scope

This document describes TreeSheets' image management system, which handles storing, displaying, and managing images embedded in cells. The system provides reference-counted image caching, hash-based deduplication, and support for PNG and JPEG formats. The architecture ensures that multiple documents sharing the same image data only store a single copy in memory, and only actively used images are persisted to disk.

For information about cell data structures that contain images, see Grid and Cell Architecture. For the rendering pipeline that displays images, see Rendering Pipeline.

---

## Core Components

### Image Storage Architecture

The `System` singleton maintains a global list of all unique images loaded across all open documents. Individual `Cell` objects reference these images via their `Text` component.

```mermaid
graph TB
    subgraph "Global System State [src/system.h]"
        ImageList["sys->imagelist<br/>vector&lt;unique_ptr&lt;Image&gt;&gt;"]
        LoadIDs["sys->loadimageids<br/>vector&lt;int&gt;<br/>Mapping during load"]
    end
    
    subgraph "Image Structure [src/image.h]"
        Hash["hash<br/>uint64_t<br/>Content-based hash"]
        Data["data<br/>vector&lt;uint8_t&gt;<br/>Raw bytes"]
        Type["type<br/>char<br/>'I'=PNG, 'J'=JPEG"]
        Scale["display_scale<br/>double<br/>UI scaling factor"]
        RefCount["trefc<br/>int<br/>Reference count"]
        SaveIdx["savedindex<br/>int<br/>Serialization index"]
    end
    
    subgraph "Cell-Level References [src/cell.h]"
        TextImage["Text::image<br/>Image*<br/>Pointer to shared image"]
        CellInstance["Cell::text<br/>Text instance"]
    end
    
    ImageList -->|contains| Hash
    ImageList -->|contains| Data
    ImageList -->|contains| Type
    ImageList -->|contains| Scale
    ImageList -->|contains| RefCount
    ImageList -->|contains| SaveIdx
    
    CellInstance -->|has| TextImage
    TextImage -.->|points to| ImageList
    
    LoadIDs -.->|maps old index to| ImageList
```

Sources: [src/system.h:18-19](), [src/image.h:1-14]()

### Image Types

TreeSheets supports two image formats, identified by single-character type codes. These codes are used during serialization and to determine the correct MIME type for exports.

| Type Code | Format | wxBitmapType | File Extension |
|-----------|--------|--------------|----------------|
| `'I'` | PNG | `wxBITMAP_TYPE_PNG` | `.png` |
| `'J'` | JPEG | `wxBITMAP_TYPE_JPEG` | `.jpg` |

Sources: [src/main.cpp:32-33](), [src/image.h:62-68]()

### Reference Counting System

Images use reference counting to manage memory and serialization. The `trefc` field tracks how many cells reference each image. During save operations, this count is refreshed to ensure only images actually used in the current document are persisted.

**Key Operations:**
- `Document::RefreshImageRefCount(bool includefolded)`: Resets all reference counts in `sys->imagelist` to 0, then traverses the document tree starting from the root to recalculate active references [src/document.h:174-174]().
- **Serialization Mapping**: The `savedindex` field is used during the save process to map the global image list index to a local file-specific index [src/document.h:183-183]().

Sources: [src/document.h:174-185](), [src/image.h:5-6]()

---

## Hash-Based Deduplication

Images are deduplicated using content-based hashing. When an image is modified via `ImageRescale`, its hash (calculated using `CalculateHash`) is updated. This ensures that identical image data is not stored multiple times in memory or on disk.

```mermaid
graph TD
    Start["Modify Image: ImageRescale(scale) [src/image.h:19]"]
    Convert["ConvertBufferToWxImage [src/image.h:21]"]
    Rescale["im.Rescale(...) [src/image.h:22]"]
    ReEncode["data = ConvertWxImageToBuffer [src/image.h:23]"]
    CalcHash["hash = CalculateHash(data) [src/image.h:24]"]
    Invalidate["bm_display = wxNullBitmap [src/image.h:25]"]
    
    Start --> Convert
    Convert --> Rescale
    Rescale --> ReEncode
    ReEncode --> CalcHash
    CalcHash --> Invalidate
```

Sources: [src/image.h:7-7](), [src/image.h:19-26]()

---

## File Format and Serialization

### Save Process

During `Document::SaveDB`, images with `trefc > 0` (active references) are written to the `.cts` file before the cell data. Each image record includes the type, display scale, and the raw data.

```mermaid
sequenceDiagram
    participant Doc as Document::SaveDB [src/document.h]
    participant Ref as RefreshImageRefCount
    participant Loop as Image Loop
    participant File as wxFFileOutputStream
    
    Doc->>Ref: RefreshImageRefCount(true)
    
    Doc->>Loop: For each image in sys->imagelist
    
    loop Each Image
        alt image.trefc > 0
            Loop->>File: Write type char ('I'/'J')
            Loop->>File: Write display_scale (Double)
            Loop->>File: Write data length (64-bit)
            Loop->>File: Write data bytes
            Loop->>Loop: image.savedindex = realindex++
        end
    end
    
    Loop->>File: Write 'D' marker
```

Sources: [src/document.h:174-187]()

### Load Process

When loading, images are read sequentially and added to the global `sys->imagelist`. The system uses `sys->loadimageids` to map indices found in the file's cell data back to the actual `Image` pointers in the global list.

Sources: [src/system.h:18-20]()

---

## Image Display

### Image::Display() Implementation

The `Display()` function lazily creates and caches the `wxBitmap` used for rendering. It handles high-DPI scaling by using the system's DIP (Device Independent Pixel) factor and the image's `display_scale`.

```mermaid
sequenceDiagram
    participant Caller
    participant Display as Image::Display() [src/image.h]
    participant Decode as ConvertBufferToWxBitmap
    participant Scale as ScaleBitmap
    
    Caller->>Display: Request bitmap
    
    alt bm_display.IsOk() == false
        Display->>Decode: Decode raw data
        Display->>Scale: Scale by (FromDIP(1.0) / display_scale)
        Note over Scale: Caches result in bm_display
    end
    
    Display-->>Caller: Return bm_display
```

Sources: [src/image.h:38-49]()

### Rendering State

The `System` object maintains a `lastimage` pointer. This is used during the rendering pipeline to optimize drawing operations by avoiding redundant state changes if the same image is drawn multiple times consecutively.

Sources: [src/system.h:61-61]()

---

## Image Scaling Operations

The `Image` struct provides methods to manipulate how images appear or are stored:

| Method | Operation | Implementation |
|--------|-----------|----------------|
| `ImageRescale(scale)` | Physical Resizing | Decodes data, rescales via `wxImage`, re-encodes, and updates hash. [src/image.h:19-26]() |
| `DisplayScale(scale)` | Relative Scaling | Divides `display_scale` by the factor and invalidates the cached bitmap. [src/image.h:28-31]() |
| `ResetScale(scale)` | Absolute Scaling | Directly sets `display_scale` and invalidates the cached bitmap. [src/image.h:33-36]() |

Sources: [src/image.h:19-36]()

---

## Image Export and Clipboard

### Export to Directory

When exporting documents (e.g., to HTML or as a collection of assets), images can be saved as separate files. The filename is generated from the image's content hash to ensure uniqueness and deduplication on the filesystem.

```mermaid
graph LR
    Export["ExportToDirectory [src/image.h]"]
    HashName["Get hash as string [src/image.h:52]"]
    Ext["GetFileExtension() [src/image.h:62]"]
    Write["wxFFileOutputStream::Write [src/image.h:58]"]
    
    Export --> HashName
    HashName --> Ext
    Ext --> Write
```

Sources: [src/image.h:51-60](), [src/image.h:62-68]()

### Clipboard and Drag-and-Drop

The `Document` class integrates images into the system clipboard and drag-and-drop operations using `wxBitmapDataObject`. This allows images within TreeSheets cells to be copied and pasted into other applications.

Sources: [src/document.h:44-45](), [src/document.h:98-100]()

---

# Page: Undo and Redo System

# Undo and Redo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/main.cpp
- src/system.h

</details>



## Purpose and Scope

The undo and redo system enables users to reverse and reapply document modifications in TreeSheets. This system captures the state of modified cells before changes are applied, stores them in an undo stack, and provides mechanisms to restore previous states. The system operates at the cell level, cloning entire cell subtrees to preserve complete state snapshots.

This page covers the undo/redo data structures, the process of creating undo entries, executing undo/redo operations, and memory management strategies.

## Core Data Structures

### UndoItem Structure

The `UndoItem` struct represents a single undo point in the document's history. Each item captures a complete snapshot of a cell's state before modification.

Title: Undo System Class Relationships
```mermaid
classDiagram
    class UndoItem {
        +vector~Selection~ "path"
        +vector~Selection~ "selpath"
        +Selection "sel"
        +unique_ptr~Cell~ "clone"
        +size_t "estimated_size"
        +uintptr_t "cloned_from"
        +int "generation"
    }
    
    class Document {
        +vector~unique_ptr~UndoItem~~ "undolist"
        +vector~unique_ptr~UndoItem~~ "redolist"
        +long "undolistsizeatfullsave"
        +AddUndo(Cell* cell)
        +Undo(list, otherlist, isredo)
    }
    
    class Cell {
        +AddUndo(Document* doc)
        +Clone(Cell* parent)
        +EstimatedMemoryUse()
    }
    
    Document o-- UndoItem : "stores in undolist/redolist"
    UndoItem --> Cell : "clone"
    Cell --> Document : "calls AddUndo"
```

**UndoItem Fields:**
- **`path`**: Navigation path from document root to the cell being modified [src/document.h:2]().
- **`selpath`**: Navigation path to the current selection anchor [src/document.h:3]().
- **`sel`**: The selection state at the time of the undo point [src/document.h:4]().
- **`clone`**: Complete deep copy of the cell before modification, managed as a `unique_ptr` [src/document.h:5]().
- **`estimated_size`**: Memory footprint estimate for the cloned cell tree [src/document.h:6]().
- **`cloned_from`**: Raw pointer to the original cell (may be invalid after cell deletion) [src/document.h:7]().
- **`generation`**: Tracking number for undo entry age [src/document.h:8]().

Sources: [src/document.h:1-9]()

### Document Undo State

The `Document` class maintains two parallel stacks for undo and redo operations:

| Field | Type | Purpose |
|-------|------|---------|
| `undolist` | `vector<unique_ptr<UndoItem>>` | Stack of past states that can be undone [src/document.h:32]() |
| `redolist` | `vector<unique_ptr<UndoItem>>` | Stack of undone states that can be redone [src/document.h:33]() |
| `undolistsizeatfullsave` | `long` | Size of `undolist` when document was last saved [src/document.h:38]() |

Sources: [src/document.h:32-38]()

## Undo Entry Creation

### AddUndo Process

Undo entries are created when document-modifying operations are initiated. The system follows a pattern where the cell being modified (or its parent) calls `AddUndo` before the modification occurs.

Title: Undo Entry Creation Workflow
```mermaid
graph TD
    UserAction["User Modifies Document"]
    
    CellAddUndo["Cell::AddUndo(doc)"]
    ResetLayout["ResetLayout()"]
    DocAddUndo["Document::AddUndo(cell)"]
    
    CreateUndoItem["Create UndoItem"]
    CloneCell["Clone cell subtree"]
    CapturePaths["Capture navigation paths"]
    CaptureSelection["Capture selection state"]
    PushToUndoList["Push to undolist"]
    ClearRedoList["Clear redolist"]
    
    UserAction --> CellAddUndo
    CellAddUndo --> ResetLayout
    CellAddUndo --> DocAddUndo
    
    DocAddUndo --> CreateUndoItem
    CreateUndoItem --> CloneCell
    CreateUndoItem --> CapturePaths
    CreateUndoItem --> CaptureSelection
    CaptureSelection --> PushToUndoList
    PushToUndoList --> ClearRedoList
```

**Common AddUndo Trigger Points:**
1. **Text Editing**: Before inserting or deleting text in a cell.
2. **Cell Deletion**: Before removing cells from a grid.
3. **Cell Movement**: Before moving cells via drag-and-drop or keyboard shortcuts.
4. **Grid Operations**: Before inserting/deleting rows or columns.
5. **Style Changes**: Before modifying cell colors, borders, or text formatting.

Sources: [src/document.h:11-45](), [src/document.h:84-92]()

### Cell Cloning Process

The undo system clones the entire cell subtree to preserve all nested state. The `Cell::Clone` method (implied by `unique_ptr<Cell> clone` [src/document.h:5]()) creates a deep copy including text, grid structures, and child cells. 

- **Selection Restoration**: When initializing a view after a state change, `InitCellSelect` [src/document.h:105-114]() is used to set the active selection based on a cell pointer and dimensions.
- **Memory Estimation**: The `UndoItem` tracks the `estimated_size` [src/document.h:6]() to manage memory consumption of the stack.

Sources: [src/document.h:5-6](), [src/document.h:105-114]()

## Executing Undo and Redo

### Undo/Redo Action Dispatch

User-initiated undo/redo commands are processed through the document's action system. The `Document` handles the logic for swapping items between the `undolist` and `redolist`.

Title: Undo Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant TSFrame
    participant Document
    participant UndoList
    participant RedoList
    participant Cell
    
    User->>TSFrame: "Ctrl+Z (Undo)"
    TSFrame->>Document: "Trigger Undo"
    
    Document->>UndoList: "Check size"
    alt "undolist not empty"
        Document->>Document: "Undo(undolist, redolist, false)"
        Document->>UndoList: "Pop top UndoItem"
        Document->>Cell: "Restore cloned state"
        Document->>RedoList: "Push current state"
        Document->>Document: "Restore paths & selection"
        Document->>TSFrame: "Refresh canvas"
    end
```

Sources: [src/document.h:32-33]()

### State Restoration Process

The restoration process performs the following steps:
1. **Pop Item**: Removes the most recent `UndoItem` from the active list.
2. **Restore Cell**: Replaces the current cell with the `clone` stored in the `UndoItem`.
3. **Restore Navigation**: Uses the stored `path` [src/document.h:2]() to navigate to the correct location in the hierarchy.
4. **Restore Selection**: Applies the stored `sel` and `selpath` [src/document.h:3-4]() to restore cursor position via `InitCellSelect` [src/document.h:105-114]().
5. **Update UI**: Triggers a canvas refresh and updates the document title via `UpdateFileName` [src/document.h:122-125]() to reflect modification status (e.g., showing `*` or `+`).

Sources: [src/document.h:1-9](), [src/document.h:32-34](), [src/document.h:105-114](), [src/document.h:122-125]()

## Memory Management

### Estimated Size Tracking

Each `UndoItem` tracks the memory footprint of its cloned cell tree using the `estimated_size` field [src/document.h:6](). This enables memory-based undo list trimming strategies to prevent the application from consuming excessive RAM during long sessions.

Sources: [src/document.h:6]()

### Save State Integration

The undo system integrates with document save operations to track modification state:

| Field | Purpose |
|-------|---------|
| `undolistsizeatfullsave` | Records `undolist` size when document is saved to disk [src/document.h:38]() |
| `modified` | Document modification flag [src/document.h:40]() |
| `lastmodsinceautosave` | Tracks changes since last automatic backup [src/document.h:37]() |

When a document is saved in `SaveDB` [src/document.h:136-197]():
1. The zoom level and current selection are captured [src/document.h:173]().
2. The `modified` status is updated via `UpdateFileName` [src/document.h:122-125]().
3. The system checks if it should create backups (`makebaks`) [src/document.h:199]().

Sources: [src/document.h:36-41](), [src/document.h:122-125](), [src/document.h:136-199]()

### Generation Tracking

The `generation` field in `UndoItem` [src/document.h:8]() enables tracking the "age" of an undo entry relative to other operations. This is useful for identifying which entries were created during the same user session or between save points.

Sources: [src/document.h:8]()

## Integration with Document Operations

### Selection and Paths

The system relies heavily on the `Selection` class and `drawpath` to ensure that after an undo, the user is looking at the same part of the document they were modifying.

Title: State Mapping from UndoItem to Document
```mermaid
graph TD
    UndoItem["UndoItem"]
    Path["path: vector<Selection>"]
    SelPath["selpath: vector<Selection>"]
    Sel["sel: Selection"]
    
    UndoItem --> Path
    UndoItem --> SelPath
    UndoItem --> Sel
    
    Path -->|"Restores"| DocDrawPath["Document::drawpath"]
    SelPath -->|"Restores"| DocSelected["Document::selected"]
```

Sources: [src/document.h:2-4](), [src/document.h:34]()

### Cell Pointer Invalidation

The `cloned_from` field [src/document.h:7]() stores the raw address of the original cell. As noted in the code, this pointer "May be dead" because the original cell might have been deleted or replaced by a subsequent undo/redo operation. It is primarily used for identifying the source of a clone during the undo/redo cycle.

Sources: [src/document.h:7]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This document describes TreeSheets' user interface layer, which provides the visual presentation and user interaction capabilities. The UI is built using the wxWidgets framework and consists of the main window (`TSFrame`), the drawing surface (`TSCanvas`), custom widgets, and event handling systems.

This page provides an architectural overview of the UI system. For detailed information about specific subsystems:

- **Event handling** (keyboard, mouse, menu events): See [Event Handling](#4.1)
- **Canvas rendering and drawing**: See [Canvas and Drawing](#4.2)
- **Menu structure and organization**: See [Menu System](#4.3)
- **Custom widgets** (color dropdowns, image dropdowns): See [Custom Widgets and UI Components](#4.4)
- **Tab management**: See [Tab Management](#4.5)
- **User preferences and settings**: See [Configuration and Preferences](#4.6)

For information about the underlying data model, see [Grid and Cell Architecture](#3.1). For rendering implementation details, see [Rendering Pipeline](#3.5). For build configuration and platform-specific UI considerations, see [Cross-Platform Considerations](#5.5).

---

## UI Architecture Overview

TreeSheets' UI follows a Model-View-Controller pattern where `TSFrame` acts as the controller, `TSCanvas` as the view, and `Document` (see [Document Management](#2.2)) as the model.

### UI Component Hierarchy

The following diagram illustrates the relationship between the main UI classes and the underlying wxWidgets components.

```mermaid
graph TB
    subgraph "Window_Hierarchy_(Code_Entities)"
        TSFrame["TSFrame (wxFrame) [src/tsframe.h:1]"]
        AuiManager["wxAuiManager aui [src/tsframe.h:12]"]
        Notebook["wxAuiNotebook* notebook [src/tsframe.h:11]"]
        TSCanvas1["TSCanvas (wxScrolledCanvas) [src/tscanvas.h:1]"]
        StatusBar["wxStatusBar (5 Panes)"]
    end
    
    subgraph "Custom_Widgets"
        ColorDropdown["ColorDropdown* [src/tsframe.h:21-23]"]
        ImageDropdown["ImageDropdown* [src/tsframe.h:24]"]
        FilterTextCtrl["wxTextCtrl* filter [src/tsframe.h:19]"]
    end
    
    subgraph "Model_Layer"
        Document["Document* doc [src/tscanvas.h:3]"]
    end
    
    TSFrame --> AuiManager
    TSFrame --> StatusBar
    AuiManager --> Notebook
    Notebook --> TSCanvas1
    
    TSFrame --> ColorDropdown
    TSFrame --> ImageDropdown
    TSFrame --> FilterTextCtrl
    
    TSCanvas1 --> Document
```

**Sources:**
- [src/tsframe.h:1-28]()
- [src/tscanvas.h:1-18]()

---

## TSFrame: Main Window

`TSFrame` is the top-level window class that manages the application's visual interface. It inherits from `wxFrame` [src/tsframe.h:1]() and coordinates all UI components, including toolbars, menus, and the tabbed document interface.

### Key Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Menu Management | Creates and manages main menus with localized strings [src/tsframe.h:116-167]() |
| UI Layout | Manages `wxAuiManager` (`aui`) for docking and panes [src/tsframe.h:12,53]() |
| Tab Management | Controls `wxAuiNotebook` for multi-document interface [src/tsframe.h:11]() |
| Event Routing | Centralized event table routing for frame-level actions [src/events.h:1-19]() |
| File History | Manages recent files via `wxFileHistory` [src/tsframe.h:9,149-151]() |
| Tray Integration | Manages `wxTaskBarIcon` for system tray support [src/tsframe.h:4,88-94]() |

**Sources:**
- [src/tsframe.h:1-167]()
- [src/events.h:1-19]()

### Menu and Toolbar System

The menu bar is constructed in the `TSFrame` constructor. Menu items are assigned action IDs (e.g., `A_EXPXML`, `wxID_SAVE`) that map to logic in the event dispatch system [src/tsframe.h:117,158](). These IDs are defined in a large enumeration in `main.cpp` [src/main.cpp:41-265](). The frame also manages the `filter` and `replaces` text controls used for search and replace operations within the grid [src/tsframe.h:19-20]().

**Sources:**
- [src/tsframe.h:19-20]()
- [src/tsframe.h:116-167]()
- [src/main.cpp:41-265]()

---

## TSCanvas: Drawing Surface

`TSCanvas` is the primary drawing surface that displays the document and handles user input. It inherits from `wxScrolledCanvas` [src/tscanvas.h:1]() and maintains a pointer to the active `Document` [src/tscanvas.h:3]().

### Interaction and Rendering

`TSCanvas` translates low-level wxWidgets events into high-level document operations. It handles complex mouse interactions including drag-and-drop selection and middle-mouse scrolling. It also supports modern interaction gestures such as pinch-to-zoom [src/tscanvas.h:21,179]().

```mermaid
sequenceDiagram
    participant WX as wxWidgets
    participant TSC as TSCanvas [src/tscanvas.h:1]
    participant DOC as Document [src/tscanvas.h:3]
    participant DC as wxDC (Paint/Client)

    WX->>TSC: EVT_PAINT [src/tscanvas.h:25]
    Note right of TSC: wxAutoBufferedPaintDC [src/tscanvas.h:42]
    TSC->>DC: Create [src/tscanvas.h:42]
    TSC->>DOC: doc->Draw(dc) [src/tscanvas.h:43]
    
    WX->>TSC: EVT_LEFT_DOWN [src/tscanvas.h:27]
    TSC->>TSC: SelectClick(mx, my, false, ...) [src/tscanvas.h:95]
    TSC->>DOC: doc->SelectClick(right) [src/tscanvas.h:90]
    TSC->>TSC: Refresh() [src/tscanvas.h:92]
    
    WX->>TSC: EVT_CHAR [src/tscanvas.h:31]
    TSC->>DOC: doc->Key(unicode, keycode, ...) [src/tscanvas.h:158]
    DOC-->>TSC: Status String
    TSC->>TSC: Refresh()
```

**Sources:**
- [src/tscanvas.h:1-18]()
- [src/tscanvas.h:21-37]()
- [src/tscanvas.h:41-44]()
- [src/tscanvas.h:83-93]()
- [src/tscanvas.h:138-161]()
- [src/tscanvas.h:179-183]()

---

## Event Flow Architecture

TreeSheets uses a centralized event processing approach to route user interactions. Event handling is split between `TSFrame` for global actions and `TSCanvas` for document-specific interactions.

### Event Mapping Overview

| Event Category | Handler Class | Key Methods |
|----------------|---------------|------------|
| Application/Frame | `TSFrame` | `OnMenu`, `OnSearch`, `OnTabChange`, `OnClosing` [src/events.h:4-17]() |
| Document View | `TSCanvas` | `OnPaint`, `OnLeftDown`, `OnChar`, `OnMouseWheel` [src/tscanvas.h:23-37]() |
| Drag and Drop | `DropTarget` | `OnDragOver`, `OnData` [src/wxtools.h:17,27]() |

For details on the event processing pipeline, see [Event Handling](#4.1).

**Sources:**
- [src/tsframe.h:88-94]()
- [src/tscanvas.h:23-37]()
- [src/wxtools.h:14-37]()
- [src/events.h:1-19]()

---

## Custom UI Components

TreeSheets utilizes several custom-drawn components to handle specialized data types like colors and images within the interface, primarily defined in `src/wxtools.h`.

- **Color Selection**: `ColorDropdown` allows users to select cell, text, and border colors with visual swatches [src/tsframe.h:21-23](). It uses `wxOwnerDrawnComboBox` [src/wxtools.h:124]() and a custom `ColorPopup` for rendering [src/wxtools.h:116]().
- **Image Selection**: `ImageDropdown` provides a visual interface for selecting icons and images to insert into cells [src/tsframe.h:24](). It manages a vector of bitmaps for display [src/wxtools.h:175]().
- **Specialized Dialogs**: Classes like `ThreeChoiceDialog` [src/wxtools.h:40]() and `DateTimeRangeDialog` [src/wxtools.h:61]() provide structured user input beyond standard wxWidgets dialogs.

For details on these components, see [Custom Widgets and UI Components](#4.4).

**Sources:**
- [src/tsframe.h:21-24]()
- [src/wxtools.h:40-176]()

---

## Multi-Document Interface

The application supports multiple open documents through a tabbed interface managed by `wxAuiNotebook`.

- **Tab Management**: The `notebook` member in `TSFrame` handles the lifecycle of document tabs [src/tsframe.h:11]().
- **Layout Persistence**: The `wxAuiManager` (`aui`) manages the layout of the notebook and toolbars [src/tsframe.h:12,53]().
- **Tab Content**: Each tab contains a `TSCanvas` instance which is linked to a unique `Document` [src/tscanvas.h:1-3]().

For details, see [Tab Management](#4.5).

**Sources:**
- [src/tsframe.h:11-12]()
- [src/tscanvas.h:1-11]()

---

## Configuration and Preferences

User settings and application preferences are managed via the `wxConfig` system, accessed through the global `sys->cfg` object.

- **Persistence**: Settings are read during `TSFrame` initialization, including toolbar visibility (`showtbar`), status bar visibility (`showsbar`), and tab orientation (`lefttabs`) [src/tsframe.h:100-102]().
- **File History**: The `wxFileHistory` object [src/tsframe.h:9]() tracks recently opened files, which are populated into the menu during startup [src/tsframe.h:150-151]().

For details, see [Configuration and Preferences](#4.6).

**Sources:**
- [src/tsframe.h:9,100-102,150-151]()

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/main.cpp
- src/system.h
- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



This page documents the event processing pipeline in TreeSheets, explaining how keyboard, mouse, and system inputs are captured, routed, and dispatched to the core logic. The system is built upon the wxWidgets event framework and bridges high-level GUI events to the hierarchical data model operations.

## Event System Architecture

TreeSheets uses a distributed event handling model where events are captured by specific UI components and then delegated to the active `Document` or `System` state. The mapping between system events and handler functions is defined in static event tables located in `src/events.h`.

### Event Routing Overview

The event pipeline connects the operating system's input events to the internal command dispatch system.

**Event Pipeline Flow**

```mermaid
graph TD
    subgraph "OS_wxWidgets_Layer"
        "wxEvent"["wxEvent (Mouse/Key/UI)"]
    end

    subgraph "Capture_Layer"
        "TSCanvas_Events"["TSCanvas Event Table<br/>[src/events.h:24-39]"]
        "TSFrame_Events"["TSFrame Event Table<br/>[src/events.h:1-19]"]
    end

    subgraph "Logic_Layer"
        "Doc_Key"["Document::Key()<br/>[src/tscanvas.h:158]"]
        "Doc_Wheel"["Document::Wheel()<br/>[src/tscanvas.h:171]"]
        "Doc_Select"["Document::SelectClick()<br/>[src/tscanvas.h:83]"]
    end

    "wxEvent" --> "TSCanvas_Events"
    "wxEvent" --> "TSFrame_Events"
    
    "TSCanvas_Events" -- "Keyboard" --> "Doc_Key"
    "TSCanvas_Events" -- "Mouse Wheel" --> "Doc_Wheel"
    "TSCanvas_Events" -- "Mouse Click" --> "Doc_Select"
    
    "TSFrame_Events" -- "Menu/Actions" --> "TSFrame::OnMenu"
```

Sources: [src/events.h:1-39](), [src/tscanvas.h:158-160](), [src/tscanvas.h:171]()

## Mouse Input Handling

Mouse interactions are primarily managed by the `TSCanvas` class [src/tscanvas.h:1](), which represents the scrollable drawing surface for TreeSheets documents.

### Interaction Modes

The system distinguishes between several mouse interaction states based on modifiers and button states:

| Interaction | Handler | Logic Path |
| :--- | :--- | :--- |
| **Hover Tracking** | `OnMotion` | Calls `doc->UpdateHover` to track cell under cursor [src/tscanvas.h:48]() |
| **Selection Click** | `OnLeftDown` | Calls `SelectClick` to update `doc->selected` [src/tscanvas.h:105]() |
| **Drag-Selection** | `OnMotion` | Merges `doc->begindrag` and `doc->hover` for multi-cell selection [src/tscanvas.h:63]() |
| **Middle-Drag Pan** | `OnMotion` | Calls `CursorScroll` for viewport panning [src/tscanvas.h:74]() |
| **Context Menu** | `OnContextMenuClick` | Pops up `frame->editmenupopup` or tag menu [src/events.h:35]() |

### Drag and Drop Support
The `DropTarget` class [src/wxtools.h:14]() extends `wxDropTarget` to facilitate cell-level drag and drop operations. It coordinates with the `Document` hover state during the drag-over phase [src/wxtools.h:17-22]() and executes the `Document::Drop()` command upon completion [src/wxtools.h:33]().

### Scroll and Zoom Logic

The `OnMouseWheel` handler [src/tscanvas.h:163-177]() implements a multi-functional scroll system:
- **Zooming**: Triggered by `CmdDown()` (or swapped via `sys->zoomscroll` [src/tscanvas.h:165]()). Calls `doc->Wheel` [src/tscanvas.h:171]().
- **Horizontal/Vertical Scrolling**: Default behavior calls `CursorScroll` using `g_scrollratewheel` [src/tscanvas.h:173-175]().
- **Modifier Combinations**: `Alt` or `Shift` with the wheel are also passed to `doc->Wheel` for specialized scaling operations [src/tscanvas.h:171]().
- **Pinch-to-Zoom**: Managed via `OnZoomGesture` which converts continuous pinch factors into discrete zoom steps [src/tscanvas.h:179-191]().

Sources: [src/tscanvas.h:46-81](), [src/tscanvas.h:163-177](), [src/tscanvas.h:179-191](), [src/wxtools.h:14-38]()

## Keyboard Input Handling

Keyboard events follow a delegation pattern where `TSCanvas` captures raw input and passes it to the `Document` for semantic processing.

### The Key Processing Pipeline

The primary entry point for keyboard input is `TSCanvas::OnChar` [src/tscanvas.h:138-161]().

**Keyboard Event Dispatch**

```mermaid
sequenceDiagram
    participant W as "wxWidgets"
    participant C as "TSCanvas::OnChar"
    participant D as "Document::Key"
    participant F as "TSFrame::SetStatus"
    
    W->>C: "EVT_CHAR (wxKeyEvent)"
    Note over C: "Filter Alt-modifiers [src/tscanvas.h:146-155]"
    C->>D: "doc->Key(unicode, code, alt, cmd, shift, unprocessed)"
    
    D-->>C: "Return Status String"
    C->>F: "frame->SetStatus(string)"
    
    alt "Key Unprocessed"
        C->>W: "ce.Skip()"
    end
```

### Key Event Filtering
`TSCanvas::OnChar` performs platform-specific filtering to ensure that keyboard shortcuts (like Alt+Key) are handled correctly by the menu system rather than being swallowed by the canvas [src/tscanvas.h:146-155](). If the document logic does not handle a key, `unprocessed` is set to true, and `ce.Skip()` is called to allow wxWidgets to continue event propagation [src/tscanvas.h:160]().

Sources: [src/tscanvas.h:138-161](), [src/events.h:33]()

## Action Dispatch System

Non-input events, such as menu selections and toolbar buttons, are routed through the `TSFrame` event table and typically handled by `TSFrame::OnMenu`.

### Menu and Action IDs
TreeSheets uses a comprehensive set of constant IDs to identify actions. These are defined as enum constants [src/main.cpp:41-265]():
- **Standard Actions**: `wxID_NEW` [src/tsframe.h:154](), `wxID_SAVE` [src/tsframe.h:158](), `A_SAVEALL` [src/main.cpp:42]().
- **Export Actions**: `A_EXPXML` [src/main.cpp:54](), `A_EXPHTMLT` [src/main.cpp:55](), `A_EXPTEXT` [src/main.cpp:60]().
- **Import Actions**: `A_IMPXML` [src/main.cpp:88](), `A_IMPTXTI` [src/main.cpp:90]().

### UI Control Synchronization
The frame manages several specialized controls that generate events:
- **Search/Filter**: `EVT_TEXT(A_SEARCH, ...)` triggers real-time filtering via `TSFrame::OnSearch` [src/events.h:5]().
- **Color Pickers**: `ColorDropdown` [src/wxtools.h:124]() components generate `EVT_COMBOBOX` for `A_CELLCOLOR`, `A_TEXTCOLOR`, and `A_BORDCOLOR`, which are routed to `TSFrame::OnChangeColor` [src/events.h:11-13]().
- **Tab Management**: `EVT_AUINOTEBOOK_PAGE_CHANGED` [src/events.h:16]() synchronizes the active document when the user switches tabs.

### System Events
The system also handles lifecycle and environment events:
- **DPI Scaling**: `EVT_DPI_CHANGED` triggers `TSFrame::OnDPIChanged` [src/events.h:2]().
- **Shutdown**: `EVT_CLOSE` triggers `TSFrame::OnClosing` [src/events.h:8]() to manage unsaved changes and tab cleanup.
- **Taskbar Interaction**: The `taskbaricon` connects events like `wxEVT_TASKBAR_LEFT_DCLICK` to `TSFrame::OnTBIDBLClick` [src/tsframe.h:89-94]().
- **Timer Events**: `System::TimerStruct` triggers `SaveCheck()` and config flushing every second [src/system.h:52-57]().

Sources: [src/events.h:1-19](), [src/tsframe.h:153-168](), [src/main.cpp:41-265](), [src/wxtools.h:124-156](), [src/system.h:52-57]()

---

# Page: Canvas and Drawing

# Canvas and Drawing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This document covers the `TSCanvas` class, which serves as the primary rendering surface for TreeSheets documents. It explains the paint event handling, platform-specific drawing strategies, viewport management, and interaction handling via mouse and keyboard events.

---

## TSCanvas Architecture

The `TSCanvas` class extends `wxScrolledCanvas` to provide a custom drawing surface that renders TreeSheets documents with scrolling support and interactive features.

### Class Relationship Diagram

```mermaid
graph TB
    subgraph "wxWidgets Library"
        wxScrolledCanvas["wxScrolledCanvas"]
    end

    subgraph "TreeSheets Codebase"
        TSCanvas["TSCanvas"]
        TSFrame["TSFrame"]
        Document["Document"]
        Selection["Selection"]
    end
    
    wxScrolledCanvas -->|"inherits"| TSCanvas [src/tscanvas.h:1-1]()
    TSCanvas -->|"references"| TSFrame [src/tscanvas.h:2-2]()
    TSCanvas -->|"owns"| Document [src/tscanvas.h:3-3]()
    Document -->|"manages"| Selection [src/selection.h:1-1]()
    
    subgraph "TSCanvas State"
        doc["doc: unique_ptr<Document>"]
        frame["frame: TSFrame*"]
        mousewheelaccum["mousewheelaccum: int"]
        lastmousepos["lastmousepos: wxPoint"]
        lastrmbwaswithctrl["lastrmbwaswithctrl: bool"]
        zoomgesturebase["zoomgesturebase: double"]
    end
```

**Sources:** [src/tscanvas.h:1-7](), [src/tscanvas.h:12-12]()

### Canvas Initialization

The constructor configures the canvas with specific wxWidgets styles to optimize for custom rendering:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Background Style | `wxBG_STYLE_PAINT` | Enables custom paint handling without default background erase [src/tscanvas.h:13-13]() |
| Background Colour | `*wxWHITE` | Default background color [src/tscanvas.h:14-14]() |
| Keyboard Scrolling | Disabled | Prevents wxWidgets from handling arrow keys for scrolling [src/tscanvas.h:15-15]() |
| Scroll Enabling | `false, false` | Disables automatic scrolling to prevent interference with custom logic [src/tscanvas.h:18-18]() |
| Touch Events | `wxTOUCH_ZOOM_GESTURE` | Enables pinch-to-zoom support on compatible hardware [src/tscanvas.h:21-21]() |

The `wxWANTS_CHARS` style flag ensures that the canvas receives all keyboard events, including special keys. The `wxFULL_REPAINT_ON_RESIZE` flag ensures proper repainting when the window is resized [src/tscanvas.h:11-11]().

**Sources:** [src/tscanvas.h:9-37]()

---

## Paint and Rendering Pipeline

### OnPaint Method and Double-Buffering

The `OnPaint` event handler implements rendering by wrapping the device context. In the current implementation, TreeSheets utilizes `wxAutoBufferedPaintDC` to handle double-buffering automatically across platforms.

```mermaid
sequenceDiagram
    participant WX as "wxWidgets Event Loop"
    participant TSCanvas as "TSCanvas::OnPaint"
    participant DC as "wxAutoBufferedPaintDC"
    participant Doc as "Document::Draw"
    
    WX->>TSCanvas: EVT_PAINT
    TSCanvas->>DC: Create(this)
    Note over TSCanvas,DC: Double-buffering handled by wxWidgets [src/tscanvas.h:42]
    TSCanvas->>Doc: Draw(dc)
    Doc->>DC: Render document [src/tscanvas.h:43]
```

**Sources:** [src/tscanvas.h:41-44]()

### Viewport Contexts

While `OnPaint` uses a paint-specific DC, other methods like `OnMotion` or `SelectClick` use `wxInfoDC` (a TreeSheets-specific alias or helper for obtaining DC information without painting) to calculate layout positions and hover states [src/tscanvas.h:47-47](), [src/tscanvas.h:84-84]().

---

## Viewport and Scrolling

### Scrolling Mechanisms

#### Programmatic Scrolling

The `CursorScroll` method provides controlled scrolling by calculating the new position relative to `GetViewStart` and updating the view via `Scroll(x, y)` [src/tscanvas.h:207-216]().

#### Mouse Wheel Scrolling

The `OnMouseWheel` handler [src/tscanvas.h:163-177]() supports multiple modes based on modifiers:

| Modifier | Behavior | Logic |
|----------|----------|---------|
| None | Vertical/Horizontal scroll | Calls `CursorScroll` with `g_scrollratewheel` [src/tscanvas.h:173-176]() |
| Ctrl | Zoom in/out | Calls `doc->Wheel` [src/tscanvas.h:171]() |
| Alt | Column width adjustment | Calls `doc->Wheel` with `alt` flag [src/tscanvas.h:171]() |
| Shift | Text size adjustment | Calls `doc->Wheel` with `shift` flag [src/tscanvas.h:171]() |

The `mousewheelaccum` [src/tscanvas.h:4-4]() field accumulates sub-wheel-delta rotations to handle high-resolution scroll wheels [src/tscanvas.h:167-170]().

**Sources:** [src/tscanvas.h:163-177](), [src/tscanvas.h:207-216]()

#### Middle Mouse Button Scrolling

Middle mouse button dragging provides direct viewport panning by calculating the delta from `lastmousepos` [src/tscanvas.h:72-74]():

```cpp
if (me.MiddleIsDown()) {
    wxPoint p = me.GetPosition() - lastmousepos;
    CursorScroll(-p.x, -p.y);
}
```

**Sources:** [src/tscanvas.h:72-74]()

### Gesture Support

TreeSheets supports pinch-to-zoom gestures on compatible hardware (macOS trackpads, touch screens). The `OnZoomGesture` method [src/tscanvas.h:179-203]() tracks a `zoomgesturebase` [src/tscanvas.h:7-7]() and triggers discrete zoom steps when the cumulative gesture factor crosses a `stepfactor` threshold of 1.4 [src/tscanvas.h:189-189]().

**Sources:** [src/tscanvas.h:179-203]()

---

## Mouse Event Handling

### Hover and Selection Updates

The `OnMotion` handler [src/tscanvas.h:46-81]() manages the interaction between the mouse position and the document's selection system.

```mermaid
graph TD
    Motion["TSCanvas::OnMotion"]
    UpdateHover["Document::UpdateHover"]
    Copy["Document::Copy(A_DRAGANDDROP)"]
    Merge["Selection::Merge"]
    UpdateStatus["TSFrame::UpdateStatus"]
    
    Motion --> UpdateHover [src/tscanvas.h:48]
    
    subgraph "Interaction Logic"
        IsDown{"Left/Right Down?"}
        AltShift{"Alt+Shift?"}
        IsThin{"doc->hover.Thin()?"}
    end
    
    Motion --> IsDown [src/tscanvas.h:49]
    IsDown -->|Yes| AltShift [src/tscanvas.h:50]
    AltShift -->|Yes| Copy [src/tscanvas.h:51]
    AltShift -->|No| IsThin [src/tscanvas.h:56]
    IsThin -->|No| Merge [src/tscanvas.h:63]
    Merge --> UpdateStatus [src/tscanvas.h:71]
```

**Sources:** [src/tscanvas.h:46-81]()

### Selection Management

- **Click Selection**: `SelectClick` [src/tscanvas.h:83-93]() uses `doc->UpdateHover` and `doc->SelectClick` to update the document state and refreshes the canvas.
- **Double Click**: `OnLeftDoubleClick` [src/tscanvas.h:129-135]() triggers `doc->DoubleClick()` which typically enters text editing mode for a cell.
- **Context Menus**: `OnContextMenuClick` [src/tscanvas.h:205-211]() displays either the standard `frame->editmenupopup` or a tag-specific menu if `lastrmbwaswithctrl` is true.

**Sources:** [src/tscanvas.h:83-93](), [src/tscanvas.h:129-135](), [src/tscanvas.h:205-211]()

---

## Custom UI Components

The system uses specialized dropdowns for cell formatting, defined in `wxtools.h`.

### Color and Image Dropdowns

- **ColorDropdown**: A `wxOwnerDrawnComboBox` [src/wxtools.h:124-156]() that renders a grid of colors using `DrawRectangle` [src/wxtools.h:1-10](). It uses a `ColorPopup` [src/wxtools.h:116-122]() to handle selection changes via `doc->ColorChange` [src/wxtools.h:120-120]().
- **ImageDropdown**: Similar to the color dropdown, it manages a list of bitmaps for insertion into the document [src/wxtools.h:175-181]().
- **DropTarget**: Implements `wxDropTarget` [src/wxtools.h:14-38]() to allow dragging content onto the canvas, updating the document hover state during `OnDragOver` [src/wxtools.h:17-22]() and performing the drop in `OnData` [src/wxtools.h:27-37]().

**Sources:** [src/wxtools.h:1-181]()

---

## Canvas Lifecycle

### Destruction

The `~TSCanvas` destructor [src/tscanvas.h:39-39]() clears the frame reference. Note that the `doc` member is a `unique_ptr<Document>` [src/tscanvas.h:3-3](), ensuring the associated document is automatically cleaned up when the canvas is destroyed.

```cpp
~TSCanvas() override { frame = nullptr; }
```

**Sources:** [src/tscanvas.h:3-3](), [src/tscanvas.h:39-39]()

---

# Page: Menu System

# Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/translations/de/ts.mo
- TS/translations/de/ts.po
- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This document describes the comprehensive menu system in TreeSheets, including the menu bar structure, context menus, action IDs, keyboard accelerators, and event routing. The menu system provides access to all document operations, preferences, and user interface controls.

For information about how menu actions are processed and dispatched to documents, see Event Handling. For UI components that appear alongside menus (toolbars, status bars), see Custom Widgets and UI Components.

---

## Menu Architecture

The TreeSheets menu system is implemented in the `TSFrame` class constructor and consists of a hierarchical structure of `wxMenu` objects. All menu items are associated with action IDs and optional keyboard accelerators.

### Menu System Overview
```mermaid
graph TB
    TSFrame["TSFrame::TSFrame"]
    MenuBar["wxMenuBar"]
    
    FileMenu["File Menu<br/>(filemenu)"]
    EditMenu["Edit Menu<br/>(editmenu)"]
    SearchMenu["Search Menu<br/>(semenu)"]
    ViewMenu["View Menu<br/>(viewmenu)"]
    OptionsMenu["Options Menu<br/>(optmenu)"]
    ScriptMenu["Script Menu<br/>(scriptmenu)"]
    LangMenu["Language Menu<br/>(langmenu)"]
    HelpMenu["Help Menu<br/>(helpmenu)"]
    
    EditPopup["Edit Popup Menu<br/>(editmenupopup)"]
    TagPopup["Tag Popup Menu"]
    
    TSFrame -->|"constructs"| MenuBar
    TSFrame -->|"creates"| EditPopup
    
    MenuBar --> FileMenu
    MenuBar --> EditMenu
    MenuBar --> SearchMenu
    MenuBar --> ViewMenu
    MenuBar --> OptionsMenu
    MenuBar --> ScriptMenu
    MenuBar --> LangMenu
    MenuBar --> HelpMenu
    
    TSFrame -->|"stores for context menu"| EditPopup
    TSCanvas["TSCanvas::OnContextMenuClick"] -->|"shows"| EditPopup
    TSCanvas -->|"shows (if lastrmbwaswithctrl)"| TagPopup
    
    Document["Document::RecreateTagMenu"] -->|"populates"| TagPopup
```

**Sources:** [src/tsframe.h:1-35](), [src/tsframe.h:116-693](), [src/tscanvas.h:33-33]()

---

## Main Menu Bar Structure

The menu bar is constructed in a specific order with nested submenus for organization. The following table summarizes the top-level menus and their primary purposes:

| Menu | Purpose | Key Submenus | Line Reference |
|------|---------|--------------|----------------|
| **File** | Document lifecycle, import/export | Export, Import, Recent Files | [src/tsframe.h:116-172]() |
| **Edit** | Core editing operations | Selection, Text Editing, Text Style, Layout, Images | [src/tsframe.h:174-468]() |
| **Search** | Find and replace functionality | (no submenus) | [src/tsframe.h:470-484]() |
| **View** | Zoom, tabs, fullscreen | Scroll, Filter | [src/tsframe.h:514-545]() |
| **Options** | Preferences and settings | Roundness, Autoexport | [src/tsframe.h:568-645]() |
| **Script** | Lobster script management | (no submenus) | [src/tsframe.h:647-665]() |
| **Language** | Evaluation system operations | Mark as | [src/tsframe.h:675-678]() |
| **Help** | Documentation and tutorials | (no submenus) | [src/tsframe.h:680-693]() |

**Sources:** [src/tsframe.h:116-693]()

---

## File Menu Hierarchy

The File menu contains document operations and import/export functionality organized into submenus:

### File and Export/Import Actions
```mermaid
graph LR
    File["File Menu"]
    
    New["New (wxID_NEW)<br/>CTRL+N"]
    Open["Open (wxID_OPEN)<br/>CTRL+O"]
    Close["Close (wxID_CLOSE)<br/>CTRL+W"]
    Recent["Recent files<br/>(submenu)"]
    Save["Save (wxID_SAVE)<br/>CTRL+S"]
    SaveAs["Save As (wxID_SAVEAS)"]
    SaveAll["Save All (A_SAVEALL)"]
    
    PageSetup["Page Setup (A_PAGESETUP)"]
    PrintScale["Set Print Scale (A_PRINTSCALE)"]
    Preview["Print preview (wxID_PREVIEW)"]
    Print["Print (wxID_PRINT)<br/>CTRL+P"]
    
    Export["Export view as<br/>(submenu)"]
    Import["Import from<br/>(submenu)"]
    
    Exit["Exit (wxID_EXIT)<br/>CTRL+Q"]
    
    File --> New
    File --> Open
    File --> Close
    File --> Recent
    File --> Save
    File --> SaveAs
    File --> SaveAll
    File --> PageSetup
    File --> PrintScale
    File --> Preview
    File --> Print
    File --> Export
    File --> Import
    File --> Exit
    
    Export --> XML["XML (A_EXPXML)"]
    Export --> HTMLTable["HTML Tables+Styling<br/>(A_EXPHTMLT)"]
    Export --> HTMLTableImg["HTML Tables+Images<br/>(A_EXPHTMLTE)"]
    Export --> HTMLBullet["HTML Bullet points<br/>(A_EXPHTMLB)"]
    Export --> HTMLOutline["HTML Outline<br/>(A_EXPHTMLO)"]
    Export --> Text["Indented Text<br/>(A_EXPTEXT)"]
    Export --> CSV["CSV (A_EXPCSV)"]
    Export --> Image["Image (A_EXPIMAGE)"]
    Export --> SVG["Vector Graphics (A_EXPSVG)"]
    
    Import --> ImpXML["XML (A_IMPXML)"]
    Import --> ImpXMLA["XML with attributes<br/>(A_IMPXMLA)"]
    Import --> ImpIndented["Indented text<br/>(A_IMPTXTI)"]
    Import --> ImpCSV["CSV (A_IMPTXTC)"]
    Import --> ImpSemi["Semicolon CSV<br/>(A_IMPTXTS)"]
    Import --> ImpTab["Tab delimited<br/>(A_IMPTXTT)"]
```

**Sources:** [src/tsframe.h:116-172]()

---

## Edit Menu Structure

The Edit menu is the most complex menu in the system, containing numerous submenus for different types of operations. It is constructed **twice** in a loop - once for the menu bar and once for the context menu popup:

### Edit Operations Mapping
```mermaid
graph TB
    EditLoop["loop(twoeditmenus, 2)"]
    EditMenu["Edit Menu instance"]
    EditPopup["editmenupopup<br/>(stored for context menu)"]
    
    EditLoop -->|"iteration 0"| EditMenu
    EditLoop -->|"iteration 1"| EditPopup
    
    Cut["Cut (wxID_CUT)<br/>CTRL+X"]
    Copy["Copy (wxID_COPY)<br/>CTRL+C"]
    CopyImages["Copy with Images<br/>(A_COPYWI)<br/>CTRL+ALT+C"]
    CopyBitmap["Copy as Bitmap<br/>(A_COPYBM)"]
    CopyContinuous["Copy Continuous Text<br/>(A_COPYCT)"]
    Paste["Paste (wxID_PASTE)<br/>CTRL+V"]
    PasteStyle["Paste Style Only<br/>(A_PASTESTYLE)<br/>CTRL+SHIFT+V"]
    Collapse["Collapse Cells<br/>(A_COLLAPSE)<br/>CTRL+L"]
    
    EditNote["Edit Note<br/>(A_EDITNOTE)<br/>CTRL+E"]
    Undo["Undo (wxID_UNDO)<br/>CTRL+Z"]
    Redo["Redo (wxID_REDO)<br/>CTRL+Y"]
    
    Delete["Delete After<br/>(A_DELETE)<br/>DEL"]
    Backspace["Delete Before<br/>(A_BACKSPACE)<br/>BACK"]
    DeleteWord["Delete Word After<br/>(A_DELETE_WORD)<br/>CTRL+DEL"]
    BackspaceWord["Delete Word Before<br/>(A_BACKSPACE_WORD)<br/>CTRL+BACK"]
    
    NewGrid["Insert New Grid<br/>(A_NEWGRID)<br/>INS"]
    Wrap["Wrap in new parent<br/>(A_WRAP)<br/>F9"]
    
    Fold["Toggle Fold<br/>(A_FOLD)<br/>F10"]
    FoldAll["Fold All<br/>(A_FOLDALL)<br/>CTRL+SHIFT+F10"]
    UnfoldAll["Unfold All<br/>(A_UNFOLDALL)<br/>CTRL+ALT+F10"]
    
    Selection["Selection (submenu)"]
    Organization["Grid Reorganization (submenu)"]
    Layout["Layout & Render Style (submenu)"]
    Images["Images (submenu)"]
    Browsing["Browsing (submenu)"]
    TextEditing["Text Editing (submenu)"]
    TextSizing["Text Sizing (submenu)"]
    TextStyle["Text Style (submenu)"]
    BorderWidth["Grid Border Width (submenu)"]
    Tag["Tag (submenu)"]
    
    EditMenu --> Cut
    EditMenu --> Copy
    EditMenu --> CopyImages
    EditMenu --> CopyBitmap
    EditMenu --> CopyContinuous
    EditMenu --> Paste
    EditMenu --> PasteStyle
    EditMenu --> Collapse
    EditMenu --> EditNote
    EditMenu --> Undo
    EditMenu --> Redo
    EditMenu --> Delete
    EditMenu --> Backspace
    EditMenu --> DeleteWord
    EditMenu --> BackspaceWord
    EditMenu --> NewGrid
    EditMenu --> Wrap
    EditMenu --> Fold
    EditMenu --> FoldAll
    EditMenu --> UnfoldAll
    EditMenu --> Selection
    EditMenu --> Organization
    EditMenu --> Layout
    EditMenu --> Images
    EditMenu --> Browsing
    EditMenu --> TextEditing
    EditMenu --> TextSizing
    EditMenu --> TextStyle
    EditMenu --> BorderWidth
    EditMenu --> Tag
```

**Sources:** [src/tsframe.h:174-468]()

### Edit Submenus Detail

The Edit menu contains ten submenus, each grouping related operations:

| Submenu | Purpose | Key Actions | Line Reference |
|---------|---------|-------------|----------------|
| **Selection** | Navigation and selection extension | Move (arrow keys), Extend (SHIFT+arrows), Move Cells (CTRL+arrows), Go To Matching Cell (F6/F7) | [src/tsframe.h:203-275]() |
| **Grid Reorganization** | Structural transformations | Transpose, Sort, Hierarchy Swap (F8), Hierarchify, Flatten | [src/tsframe.h:330-342]() |
| **Layout & Render Style** | Visual layout options | Vertical/Horizontal layouts, Grid/Bubble/Line styles | [src/tsframe.h:377-397]() |
| **Images** | Image operations | Add, Save as, Scale, Embed as JPEG/PNG, Remove | [src/tsframe.h:344-369]() |
| **Browsing** | External link handling | Open link in browser (F5), Open file (F4) | [src/tsframe.h:371-375]() |
| **Text Editing** | Cursor movement within cells | Cursor navigation, Word movement, Text mode entry/exit | [src/tsframe.h:277-304]() |
| **Text Sizing** | Font size adjustments | Increase/Decrease size, Reset, Shrink sub-grids, Column width | [src/tsframe.h:176-193]() |
| **Text Style** | Text formatting | Bold (CTRL+B), Italic (CTRL+I), Underline (CTRL+U), Strikethrough (CTRL+T), Typewriter (CTRL+ALT+T) | [src/tsframe.h:306-322]() |
| **Set Grid Border Width** | Border thickness | Border 0-5 (CTRL+SHIFT+9, CTRL+SHIFT+1-5) | [src/tsframe.h:195-201]() |
| **Tag** | Cell tagging system | Add/Remove tags, Set tag via CTRL+RMB | [src/tsframe.h:324-328]() |

**Sources:** [src/tsframe.h:176-465]()

---

## Action ID System

All menu items are associated with action IDs defined as constants in an anonymous enum.

### Action ID Categories
```mermaid
graph TB
    ActionIDs["Action ID Constants (main.cpp)"]
    
    Standard["Standard wxWidgets IDs"]
    Custom["Custom TreeSheets IDs"]
    
    ActionIDs --> Standard
    ActionIDs --> Custom
    
    Standard --> wxID_NEW
    Standard --> wxID_OPEN
    Standard --> wxID_CLOSE
    Standard --> wxID_SAVE
    Standard --> wxID_SAVEAS
    Standard --> wxID_EXIT
    Standard --> wxID_CUT
    Standard --> wxID_COPY
    Standard --> wxID_PASTE
    Standard --> wxID_UNDO
    Standard --> wxID_REDO
    Standard --> wxID_FIND
    Standard --> wxID_REPLACE
    Standard --> wxID_ABOUT
    Standard --> wxID_HELP
    Standard --> Others["...and more"]
    
    Custom --> FileActions["File Actions<br/>(A_SAVEALL, A_PAGESETUP, etc.)"]
    Custom --> ExportActions["Export Actions<br/>(A_EXPXML, A_EXPHTMLT, etc.)"]
    Custom --> ImportActions["Import Actions<br/>(A_IMPXML, A_IMPTXTI, etc.)"]
    Custom --> EditActions["Edit Actions<br/>(A_DELETE, A_BACKSPACE, etc.)"]
    Custom --> SelectionActions["Selection Actions<br/>(A_LEFT, A_RIGHT, A_SLEFT, etc.)"]
    Custom --> LayoutActions["Layout Actions<br/>(A_V_GS, A_H_BS, A_TEXTGRID, etc.)"]
    Custom --> ImageActions["Image Actions<br/>(A_IMAGE, A_IMAGESCP, etc.)"]
    Custom --> ViewActions["View Actions<br/>(A_ZOOMIN, A_ZOOMOUT, etc.)"]
    Custom --> FilterActions["Filter Actions<br/>(A_FILTEROFF, A_FILTERS, etc.)"]
    Custom --> OptionActions["Option Actions<br/>(A_CUSTKEY, A_SETLANG, etc.)"]
    Custom --> ScriptActions["Script Actions<br/>(A_ADDSCRIPT, A_DETSCRIPT, etc.)"]
```

**Sources:** [src/main.cpp:41-262]()

### MyAppend Function

The `MyAppend` function is used throughout menu construction to add items with consistent formatting:

```cpp
void MyAppend(wxMenu *menu, int id, const wxString &label, const wxString &help = wxEmptyString, wxItemKind kind = wxITEM_NORMAL);
```

This function handles action ID registration, label text with optional keyboard shortcut (separated by `\t`), and tooltip text for the status bar.

**Sources:** [src/tsframe.h:116-693]()

---

## Keyboard Accelerators

Keyboard accelerators are embedded in menu item labels using the `\t` separator. The accelerator string is platform-specific in some cases.

### Platform-Specific Accelerators
```mermaid
graph LR
    Platform{"Platform"}
    
    Mac["macOS<br/>__WXMAC__"]
    Windows["Windows"]
    Linux["Linux<br/>__WXGTK__"]
    
    Platform --> Mac
    Platform --> Windows
    Platform --> Linux
    
    Mac --> MacCTRL["CTRL = CMD modifier<br/>(CTRLORALT = CTRL)"]
    Windows --> WinCTRL["CTRL = CTRL key<br/>(CTRLORALT = ALT)"]
    Linux --> LinuxCTRL["CTRL = CTRL key<br/>(CTRLORALT = ALT)"]
    
    Mac --> MacSpecial["Some keys omitted<br/>(e.g., TAB conflicts)"]
    Linux --> LinuxSpecial["Arrow keys without<br/>modifier shown in text"]
    Windows --> WinNormal["Standard shortcuts"]
```

**Macro Definitions:**
- `CTRLORALT`: Defined as `"CTRL"` on macOS, `"ALT"` elsewhere [src/tsframe.h:105-108]()
- `ALTORCTRL`: Defined as `"ALT"` on macOS, `"CTRL"` elsewhere [src/tsframe.h:110-114]()

### Common Accelerator Patterns

| Category | Examples | Line References |
|----------|----------|-----------------|
| **Document** | CTRL+N (New), CTRL+O (Open), CTRL+S (Save), CTRL+W (Close) | [src/tsframe.h:154-159]() |
| **Editing** | CTRL+X (Cut), CTRL+C (Copy), CTRL+V (Paste), CTRL+Z (Undo), CTRL+Y (Redo) | [src/tsframe.h:400-419]() |
| **Text Style** | CTRL+B (Bold), CTRL+I (Italic), CTRL+U (Underline), CTRL+T (Strikethrough) | [src/tsframe.h:307-311]() |
| **Navigation** | Arrow keys (Move), SHIFT+Arrow (Extend), CTRL+Arrow (Move Cells) | [src/tsframe.h:221-253]() |
| **View** | F11 (Fullscreen), F12 (Scaled), CTRL+PGUP/PGDN (Zoom), CTRL+F (Search) | [src/tsframe.h:471,515-542]() |
| **Special** | F5 (Browse link), F9 (Wrap), F10 (Fold), ESC (Cancel) | [src/tsframe.h:268,304,372,444]() |

**Sources:** [src/tsframe.h:105-693]()

### Platform Workarounds

On Linux (`__WXGTK__`), certain accelerators conflict with system behavior:
- TAB and SHIFT+TAB: Shown in descriptive text but not in accelerator string [src/tsframe.h:205-217]()
- Arrow keys: Shown as text descriptions rather than key bindings [src/tsframe.h:221-247]()
- CTRL+TAB: Conflicts with CTRL+I on Linux, so tab switching must use CTRL+SHIFT+TAB [src/tsframe.h:518-526]()

**Sources:** [src/tsframe.h:205-226,518-526]()

---

## Context Menus

TreeSheets uses context menus (right-click menus) to provide quick access to editing operations based on context.

### Context Menu Logic
```mermaid
graph TB
    RightClick["Right Mouse Button Click"]
    
    CtrlCheck{"CTRL held during<br/>right-click?"}
    
    TagMenu["Tag Popup Menu"]
    EditMenu["Edit Popup Menu"]
    
    RightClick --> TSCanvas_OnRightDown["TSCanvas::OnRightDown"]
    TSCanvas_OnRightDown -->|"stores ctrl state"| lastrmbwaswithctrl["lastrmbwaswithctrl"]
    TSCanvas_OnRightDown --> TSCanvas_OnContextMenuClick["TSCanvas::OnContextMenuClick"]
    
    TSCanvas_OnContextMenuClick --> CtrlCheck
    
    CtrlCheck -->|"true"| TagMenu
    CtrlCheck -->|"false"| EditMenu
```

**Sources:** [src/tscanvas.h:120-127](), [src/tscanvas.h:33-33]()

### Edit Menu Popup

The edit menu popup (`editmenupopup`) is a shared instance created during the second iteration of the edit menu construction loop. It contains the same items as the Edit menu bar entry.

**Creation:**
[src/tsframe.h:467-468]()
```cpp
loop(twoeditmenus, 2) {
    // ... menu construction ...
    if (!twoeditmenus) editmenupopup = editmenu;
}
```

**Sources:** [src/tsframe.h:467-468]()

### Tag Menu

The tag menu is dynamically created when the user right-clicks with CTRL held. It is populated with the current set of tags in the document.

**Purpose:** Allows quick assignment of predefined tags to cells without typing.

**Sources:** [src/tsframe.h:324-328]()

---

## Event Routing

All menu events are routed through a single event handler in `TSFrame`.

### Menu Action Dispatch
```mermaid
sequenceDiagram
    participant User
    participant wxWidgets
    participant TSFrame
    participant Document
    participant System
    
    User->>wxWidgets: Click menu item or<br/>press accelerator
    wxWidgets->>TSFrame: EVT_MENU(wxID_ANY)
    TSFrame->>TSFrame: OnMenu(wxCommandEvent)
    
    alt Standard document action
        TSFrame->>Document: doc->Action(id)
        Document->>System: Perform operation
        System-->>Document: Result
    else Special system action
        TSFrame->>TSFrame: Handle directly
    end
```

**Event Table Entry:**
The `TSFrame` uses `Bind` or event tables to route `EVT_MENU` to `TSFrame::OnMenu`.

**Sources:** [src/tsframe.h:1-28]()

---

## Special Menu Features

### Recent Files Menu

The File menu includes a recent files submenu managed by `wxFileHistory`:

[src/tsframe.h:9,149-151]() shows the initialization:
```cpp
wxFileHistory filehistory;
// ...
auto recentmenu = new wxMenu();
filehistory.UseMenu(recentmenu);
filehistory.AddFilesToMenu();
```

**Sources:** [src/tsframe.h:9,149-151]()

### Script Menu (Lobster Scripts)

When compiled with `ENABLE_LOBSTER`, TreeSheets includes a Script menu that dynamically populates with available Lobster scripts:

[src/tsframe.h:6-8,647-665]() shows the implementation:
```cpp
#ifdef ENABLE_LOBSTER
    wxMenu *scriptmenu {nullptr};
#endif
// ...
scriptmenu = new wxMenu();
```

**Sources:** [src/tsframe.h:6-8,647-665]()

### Check and Radio Menu Items

Some menu items use `AppendCheckItem` or `AppendRadioItem` to show toggle or selection states:

- **Toggles**: Case-sensitive search [src/tsframe.h:472-473](), Show Toolbar [src/tsframe.h:591-594](), Autosave [src/tsframe.h:625-627]().
- **Radios**: Border roundness values 0-6 [src/tsframe.h:547-555](), Auto-export HTML options [src/tsframe.h:557-566]().

**Sources:** [src/tsframe.h:472-644]()

---

## Color and Image Dropdown Menus

Special dropdown menus integrated into the toolbar provide quick access to colors and images:

[src/tsframe.h:21-24]() declares these dropdown members:
```cpp
ColorDropdown *cellcolordropdown {nullptr};
ColorDropdown *textcolordropdown {nullptr};
ColorDropdown *bordercolordropdown {nullptr};
ImageDropdown *imagedropdown {nullptr};
```

These are implemented using `wxOwnerDrawnComboBox` to render color swatches and image previews directly in the dropdown list.

**Sources:** [src/tsframe.h:21-24](), [src/wxtools.h:124-156](), [src/wxtools.h:175-177]()

---

# Page: Custom Widgets and UI Components

# Custom Widgets and UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



This document describes the custom wxWidgets-based UI components and specialized dialogs used throughout TreeSheets. These components extend the standard wxWidgets library to provide TreeSheets-specific functionality for color selection, image management, and user interaction.

For information about the main window and canvas components, see [src/tscanvas.h:1-21](). For general event handling mechanisms, see [src/tsframe.h:1-114]().

## Overview of Custom Components

TreeSheets implements several custom wxWidgets controls to provide specialized functionality beyond what the standard wxWidgets library offers. These components are primarily defined in `src/wxtools.h` and used throughout the main frame.

Title: Custom UI Component Architecture
```mermaid
graph TB
    subgraph "Custom Color Components"
        ColorDropdown["ColorDropdown<br/>(wxOwnerDrawnComboBox)"]
        ColorPopup["ColorPopup<br/>(wxVListBoxComboPopup)"]
        PickColor["PickColor()<br/>utility function"]
    end
    
    subgraph "Custom Image Components"
        ImageDropdown["ImageDropdown<br/>(wxOwnerDrawnComboBox)"]
        ImagePopup["ImagePopup<br/>(wxVListBoxComboPopup)"]
    end
    
    subgraph "Custom Dialogs"
        ThreeChoiceDialog["ThreeChoiceDialog<br/>(wxDialog)"]
        DateTimeRangeDialog["DateTimeRangeDialog<br/>(wxDialog)"]
    end
    
    subgraph "Drag and Drop"
        DropTarget["DropTarget<br/>(wxDropTarget)"]
    end
    
    subgraph "TSFrame Integration"
        TSFrame["TSFrame"]
        cellcolordropdown["cellcolordropdown"]
        textcolordropdown["textcolordropdown"]
        bordercolordropdown["bordercolordropdown"]
        imagedropdown["imagedropdown"]
    end
    
    ColorDropdown --> ColorPopup
    ImageDropdown --> ImagePopup
    
    TSFrame --> cellcolordropdown
    TSFrame --> textcolordropdown
    TSFrame --> bordercolordropdown
    TSFrame --> imagedropdown
    
    cellcolordropdown -.-> ColorDropdown
    textcolordropdown -.-> ColorDropdown
    bordercolordropdown -.-> ColorDropdown
    imagedropdown -.-> ImageDropdown
    
    ColorDropdown -.uses.-> PickColor
```

**Sources:** [src/wxtools.h:14-182](), [src/tsframe.h:21-24]()

## Color Selection Components

### ColorDropdown Class

The `ColorDropdown` class extends `wxOwnerDrawnComboBox` to provide a visual color picker with predefined colors and a custom color option. Each color is rendered as a filled rectangle in the dropdown menu.

Title: Color Selection Class Relationship
```mermaid
classDiagram
    class wxOwnerDrawnComboBox {
        <<wxWidgets>>
    }
    
    class ColorDropdown {
        +ColorDropdown(parent, id, sel)
        +OnMeasureItem(item) wxCoord
        +OnMeasureItemWidth(item) wxCoord
        +OnDrawBackground(dc, rect, item, flags)
        +OnDrawItem(dc, rect, item, flags)
    }
    
    class ColorPopup {
        +OnComboDoubleClick()
    }
    
    wxOwnerDrawnComboBox <|-- ColorDropdown
    wxVListBoxComboPopup <|-- ColorPopup
    ColorDropdown --> ColorPopup : uses
```

**Key Features:**
- **Visual color preview**: Each item displays the actual color in a rectangle [src/wxtools.h:146-148]().
- **Custom color support**: Index `CUSTOMCOLORIDX` shows "Custom" text with user-defined color [src/wxtools.h:149-155]().
- **Double-click interaction**: Handled by `ColorPopup::OnComboDoubleClick()` which triggers document updates via `ColorChange` [src/wxtools.h:119-121]().
- **DPI Awareness**: Sizes are scaled using `FromDIP` for high-DPI displays [src/wxtools.h:128-136]().

**Constructor Signature:**
```cpp
ColorDropdown(wxWindow *parent, wxWindowID id, int sel)
```
[src/wxtools.h:124-133]()

**Rendering Methods:**
| Method | Purpose | Return Value |
|--------|---------|--------------|
| `OnMeasureItem()` | Sets item height | `FromDIP(22)` pixels [src/wxtools.h:135]() |
| `OnMeasureItemWidth()` | Sets item width | `FromDIP(40)` pixels [src/wxtools.h:136]() |
| `OnDrawBackground()` | Draws item background | void [src/wxtools.h:138-144]() |
| `OnDrawItem()` | Draws color rectangle | void [src/wxtools.h:146-155]() |

**Sources:** [src/wxtools.h:116-156]()

### ColorPopup Class

`ColorPopup` provides the popup control implementation for `ColorDropdown`, handling double-click events to trigger color changes in the document.

**Functionality:**
- Inherits from `wxVListBoxComboPopup` [src/wxtools.h:116]().
- Calls `doc->ColorChange()` on double-click, passing the control ID and current selection [src/wxtools.h:120-121]().

**Sources:** [src/wxtools.h:116-122]()

### Color Picking Utility

The `PickColor()` function provides a system-native color picker dialog:

```cpp
static uint PickColor(wxWindow *parent, uint defaultcolor)
```

This function:
1. Opens `wxGetColourFromUser()` dialog [src/wxtools.h:159]().
2. Converts `wxColour` to TreeSheets' `uint` RGB format (Blue/Green/Red byte order) [src/wxtools.h:160]().
3. Returns `-1` if the user cancels the dialog [src/wxtools.h:161]().

**Sources:** [src/wxtools.h:158-162]()

## Image Selection Components

### ImageDropdown Class

`ImageDropdown` extends `wxOwnerDrawnComboBox` to display a gallery of image thumbnails loaded from a directory. It supports selecting pre-existing images to insert into cells.

Title: Image Dropdown Data Flow
```mermaid
graph LR
    ImageDropdown["ImageDropdown"] --> FillBitmapVector["FillBitmapVector()"]
    FillBitmapVector --> LoadPNG["Load PNG files"]
    FillBitmapVector --> bitmaps_display["vector<unique_ptr<wxBitmap>><br/>bitmaps_display"]
    
    ImageDropdown --> OnDrawItem["OnDrawItem()"]
    OnDrawItem --> ImageDraw["sys->ImageDraw()"]
```

**Member Variables:**
- `vector<unique_ptr<wxBitmap>> bitmaps_display`: Scaled bitmap thumbnails for display [src/wxtools.h:176]().
- `wxArrayString filenames`: Corresponding file paths [src/wxtools.h:177]().
- `const int image_space`: Size constant (22 pixels) [src/wxtools.h:178]().

**Constructor:**
```cpp
ImageDropdown(wxWindow *parent, const wxString &directory)
```

The constructor:
1. Calls `FillBitmapVector()` to load images from the specified directory [src/wxtools.h:181]().
2. Creates the combobox [src/wxtools.h:182-183]().
3. Sets up `ImagePopup` control [src/wxtools.h:184]().
4. Configures popup height to 3/4 of the screen [src/wxtools.h:186]().

**Sources:** [src/wxtools.h:175-186]()

### ImagePopup Class

Similar to `ColorPopup`, `ImagePopup` handles double-click events on image dropdown items:

```cpp
void OnComboDoubleClick() {
    auto filename = GetString(GetSelection());
    sys->frame->GetCurrentTab()->doc->ImageChange(filename, dd_icon_res_scale);
}
```

**Parameters:**
- `filename`: Full path to selected image [src/wxtools.h:170]().
- `dd_icon_res_scale`: Constant defined as `3.0` for scaling dropdown icons [src/wxtools.h:166]().

**Sources:** [src/wxtools.h:168-173]()

## Specialized Dialogs

### ThreeChoiceDialog

A custom dialog that presents three button choices instead of the standard OK/Cancel pattern. Used for scenarios requiring three distinct outcomes.

Title: ThreeChoiceDialog Layout Structure
```mermaid
graph TB
    ThreeChoiceDialog["ThreeChoiceDialog"]
    wxBoxSizer["wxBoxSizer(wxVERTICAL)"]
    StaticText["wxStaticText<br/>(message)"]
    ButtonSizer["wxBoxSizer(wxHORIZONTAL)"]
    Button0["wxButton(0, ch1)"]
    Button1["wxButton(1, ch2)"]
    Button2["wxButton(2, ch3)"]
    
    ThreeChoiceDialog --> wxBoxSizer
    wxBoxSizer --> StaticText
    wxBoxSizer --> ButtonSizer
    ButtonSizer --> Button0
    ButtonSizer --> Button1
    ButtonSizer --> Button2
    
    Button0 -.OnButton.-> EndModal0["EndModal(0)"]
    Button1 -.OnButton.-> EndModal1["EndModal(1)"]
    Button2 -.OnButton.-> EndModal2["EndModal(2)"]
```

**Constructor Parameters:**
```cpp
ThreeChoiceDialog(wxWindow *parent, 
                  const wxString &title,
                  const wxString &msg,
                  const wxString &ch1,  // Button 0
                  const wxString &ch2,  // Button 1
                  const wxString &ch3)  // Button 2
```
[src/wxtools.h:40-43]()

**Layout:**
- Vertical box sizer containing message text [src/wxtools.h:44-45]().
- Horizontal button sizer with stretch spacers for even distribution [src/wxtools.h:46-51]().
- Buttons return IDs 0, 1, or 2 via `EndModal()` [src/wxtools.h:56]().

**Sources:** [src/wxtools.h:40-59]()

### DateTimeRangeDialog

Provides a comprehensive date and time range selector using wxWidgets' date/time picker controls.

**UI Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `introtext` | `wxStaticText` | Instructions label [src/wxtools.h:62]() |
| `startdate` | `wxDatePickerCtrl` | Start date selection [src/wxtools.h:64]() |
| `starttime` | `wxTimePickerCtrl` | Start time selection [src/wxtools.h:65]() |
| `enddate` | `wxDatePickerCtrl` | End date selection [src/wxtools.h:67]() |
| `endtime` | `wxTimePickerCtrl` | End time selection [src/wxtools.h:68]() |

**DateTime Combination Logic:**

When OK is clicked, the dialog combines date and time values:

```cpp
int starthour, startmin, startsec;
starttime.GetTime(&starthour, &startmin, &startsec);
wxTimeSpan starttimespan(starthour, startmin, startsec);
// ... same for end time ...
begin = startdate.GetValue().Add(starttimespan);
end = enddate.GetValue().Add(endtimespan);
```
[src/wxtools.h:97-109]()

**Sources:** [src/wxtools.h:61-114]()

## Drag and Drop Support

### DropTarget Class

`DropTarget` extends `wxDropTarget` to provide custom drag-and-drop behavior for TreeSheets documents.

Title: Drag and Drop Interaction Sequence
```mermaid
sequenceDiagram
    participant User
    participant DropTarget
    participant TSCanvas
    participant Document
    
    User->>DropTarget: Drag over (x, y)
    DropTarget->>TSCanvas: GetCurrentTab()
    DropTarget->>Document: UpdateHover(dc, x, y)
    DropTarget-->>User: Return wxDragCopy or wxDragNone
    
    User->>DropTarget: OnDrop at (x, y)
    DropTarget->>Document: Check hover.grid != nullptr
    DropTarget-->>User: Return true/false
    
    User->>DropTarget: OnData (x, y)
    DropTarget->>DropTarget: GetData()
    DropTarget->>Document: SelectClick()
    DropTarget->>Document: Drop()
    DropTarget->>TSCanvas: Refresh()
    DropTarget-->>User: Return wxDragCopy
```

**Key Methods:**

- **OnDragOver**: Updates hover state via `canvas->doc->UpdateHover()` and returns `wxDragCopy` if hovering over a valid grid [src/wxtools.h:17-22]().
- **OnDrop**: Validates drop location by checking `doc->hover.grid` [src/wxtools.h:24-26]().
- **OnData**: Retrieves dropped data, updates the selection via `SelectClick()`, and triggers the drop operation in the document [src/wxtools.h:27-37]().

**Sources:** [src/wxtools.h:14-38]()

## Integration and Helper Functions

### Drawing Utilities

**DrawRectangle Function:**
A utility for rendering filled or outlined rectangles. It applies `LightColor()` transformation to the input color to handle system color masks [src/wxtools.h:1-10]().

**LightColor and SwapColor:**
- `LightColor(uint color)`: Applies `sys->colormask` to the color for visual adjustments [src/wxtools.h:164]().
- `SwapColor(uint c)`: Swaps red and blue components using bitwise operations [src/wxtools.h:12]().

### Event Integration

The custom widgets are integrated into the application's event loop through the main frame's members.

| Member Variable | Widget Type | Usage |
|-----------|-------------|---------------|
| `cellcolordropdown` | `ColorDropdown` | Cell background color selection [src/tsframe.h:21]() |
| `textcolordropdown` | `ColorDropdown` | Text foreground color selection [src/tsframe.h:22]() |
| `bordercolordropdown` | `ColorDropdown` | Grid border color selection [src/tsframe.h:23]() |
| `imagedropdown` | `ImageDropdown` | Cell image selection [src/tsframe.h:24]() |

**Sources:** [src/wxtools.h:1-12](), [src/tsframe.h:21-24]()

---

# Page: Tab Management

# Tab Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This document describes the multi-document tab interface in TreeSheets. The tab system allows multiple TreeSheets documents to be open simultaneously within a single application window, with each document displayed in its own tab. The tab interface is implemented using the `wxAuiNotebook` control from the wxWidgets Advanced User Interface (AUI) library.

**Sources:** [src/tsframe.h:11](), [src/tscanvas.h:1-3]()

---

## Architecture Overview

The tab management system is integrated into the main application frame and utilizes a hierarchical containment model where the notebook acts as the primary container for document views.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Frame Layer (UI Shell)"
        TSFrame["TSFrame (Main Window)"]
        Notebook["wxAuiNotebook (Tab Container)"]
        AUI["wxAuiManager (Layout Manager)"]
    end
    
    subgraph "Per-Tab Layer (View)"
        TSCanvas1["TSCanvas (Scrollable View 1)"]
        TSCanvas2["TSCanvas (Scrollable View 2)"]
    end
    
    subgraph "Document Layer (Data)"
        Doc1["Document (Data 1)"]
        Doc2["Document (Data 2)"]
    end
    
    TSFrame -- "owns" --> Notebook
    TSFrame -- "uses" --> AUI
    Notebook -- "contains pages" --> TSCanvas1
    Notebook -- "contains pages" --> TSCanvas2
    
    TSCanvas1 -- "owns (unique_ptr)" --> Doc1
    TSCanvas2 -- "owns (unique_ptr)" --> Doc2
    
    TSCanvas1 -- "back-reference" --> TSFrame
```

**Diagram: Tab Management Component Hierarchy**

The `TSFrame` class manages the application's top-level UI, including the `wxAuiNotebook *notebook` pointer [src/tsframe.h:11]() and the `wxAuiManager aui` instance [src/tsframe.h:12](). Each tab in the notebook is a `TSCanvas` object [src/tscanvas.h:1](), which serves as the scrollable viewport for a document. Each `TSCanvas` instance holds a `unique_ptr<Document> doc` [src/tscanvas.h:3](), ensuring that the document's lifecycle is tied to its tab's lifecycle.

**Sources:** [src/tsframe.h:11-12](), [src/tscanvas.h:1-11]()

---

## Tab Lifecycle and Configuration

### Initialization and UI Settings

The tab interface supports persistent user configurations stored via `wxConfig` (accessed via `sys->cfg`). During `TSFrame` initialization, settings such as tab positioning are retrieved:

*   **Tab Placement**: The `lefttabs` configuration determines if tabs are displayed on the side or the top [src/tsframe.h:102]().
*   **Visibility**: Global visibility for the toolbar (`showtbar`) and status bar (`showsbar`) affects the available screen real estate for the notebook [src/tsframe.h:100-101]().
*   **Layout Management**: The `wxAuiManager` is configured to manage the frame window via `aui.SetManagedWindow(this)` [src/tsframe.h:53]().

### Tab Creation (New/Open)

Tabs are created when the user initiates a "New" or "Open" action. These actions are mapped to standard wxWidgets IDs in the file menu:

| Action | ID | Description |
|--------|----|-------------|
| New Document | `wxID_NEW` | Creates a new empty document tab [src/tsframe.h:154]() |
| Open Document | `wxID_OPEN` | Loads an existing file into a new tab [src/tsframe.h:155]() |
| Recent Files | `filehistory` | Reopens a recently used file [src/tsframe.h:9](), [src/tsframe.h:157]() |

**Sources:** [src/tsframe.h:9](), [src/tsframe.h:53](), [src/tsframe.h:100-103](), [src/tsframe.h:154-157]()

---

## Event Handling and Interaction

### Tab Navigation and Switching

The system relies on event propagation between the `TSCanvas` and `TSFrame`. When a tab is switched or interacted with, the following mechanisms are involved:

1.  **Focus Management**: When a tab becomes active, `TSCanvas` ensures keyboard input is routed to the correct document. In `TSCanvas::OnLeftDown`, `SetFocus()` is called to ensure the specific tab receives events [src/tscanvas.h:101]().
2.  **Accelerator Support**: Keyboard shortcuts for tab operations are defined in the menu system, such as `CTRL+W` for closing the current tab [src/tsframe.h:156]() and `CTRL+N` for a new tab [src/tsframe.h:154]().
3.  **Taskbar Integration**: The `wxTaskBarIcon` in `TSFrame` handles clicks to restore the window, which may involve focusing the notebook [src/tsframe.h:89-94]().
4.  **Drag and Drop**: The `DropTarget` structure facilitates inter-document or intra-document drag-and-drop operations by obtaining the current active tab via `sys->frame->GetCurrentTab()` [src/wxtools.h:18]().

### Closing Tabs

The closing process is handled by `TSFrame`, which monitors if a close request originated from the tab's close button ("close box") via the `fromclosebox` boolean flag [src/tsframe.h:16]().

```mermaid
sequenceDiagram
    participant User
    participant TSFrame
    participant Notebook["wxAuiNotebook"]
    participant TSCanvas
    participant Document

    User->>Notebook: Clicks Close (X)
    Notebook->>TSFrame: EVT_AUINOTEBOOK_PAGE_CLOSE
    Note over TSFrame: fromclosebox = true
    TSFrame->>TSCanvas: Check Document State
    TSCanvas->>Document: isModified?
    alt isModified == true
        TSFrame->>User: Show Save Confirmation (wxID_SAVE/wxID_SAVEAS)
    end
    TSFrame->>Notebook: DeletePage(index)
    Notebook->>TSCanvas: Destructor
    TSCanvas->>Document: unique_ptr Destructor
```

**Diagram: Tab Closing Sequence**

The `TSFrame` manages the "Save All" operation via the `A_SAVEALL` action ID [src/tsframe.h:161](), which iterates through all open tabs in the notebook and triggers the save logic for each document.

**Sources:** [src/tsframe.h:16](), [src/tsframe.h:89-94](), [src/tsframe.h:154-156](), [src/tsframe.h:161](), [src/tscanvas.h:1-11](), [src/wxtools.h:18-29]()

---

## UI Integration

### Menu Integration

The `TSFrame` populates its menu with tab-related actions. The "File" menu contains the primary lifecycle commands:

*   **New (`wxID_NEW`)**: [src/tsframe.h:154]()
*   **Open (`wxID_OPEN`)**: [src/tsframe.h:155]()
*   **Close (`wxID_CLOSE`)**: [src/tsframe.h:156]()
*   **Save All (`A_SAVEALL`)**: [src/tsframe.h:161]()

### Custom Tab Controls and Refresh Logic

While `wxAuiNotebook` provides the standard tab UI, `TSFrame` enhances this with custom rendering and management:

*   **Icons**: Uses `foldicon` [src/tsframe.h:15]() and other bitmaps like `line_nw`/`line_sw` [src/tsframe.h:13-14]() for visual feedback within the document views inside the tabs.
*   **AUI Management**: Uses `wxAuiManager aui` to handle the docking and layout of the notebook within the frame [src/tsframe.h:12]().
*   **Refresh Optimization**: The `TSFrame` maintains a `refreshhack` counter and `refreshhackinstances` to manage UI refresh cycles across multiple tabs and prevent redundant redraws during bulk operations [src/tsframe.h:26-27]().
*   **Active Tab Access**: Helper functions in `TSFrame` (referenced in `wxtools.h`) allow other components to access the `TSCanvas` of the currently selected tab using `GetCurrentTab()` [src/wxtools.h:18]().

**Sources:** [src/tsframe.h:12-15](), [src/tsframe.h:26-27](), [src/tsframe.h:154-161](), [src/wxtools.h:18-21]()

---

# Page: Configuration and Preferences

# Configuration and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document.h
- src/main.cpp
- src/system.h
- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



## Purpose and Scope

This page documents TreeSheets' configuration and preference system, covering how user settings are persisted, loaded, and managed throughout the application lifecycle. The system handles UI preferences (toolbar visibility, fonts), document settings (print setup, view modes), and behavioral preferences (autosave, backup creation, search options).

The configuration system is primarily managed by the `System` singleton class, which abstracts the underlying `wxConfigBase` implementation.

---

## Configuration System Architecture

TreeSheets uses wxWidgets' `wxConfigBase` abstraction to store user preferences persistently. The system supports both registry-based storage (Windows) and file-based storage (portable mode, Linux/macOS).

**Diagram: Configuration System Components**

```mermaid
graph TB
    subgraph "Application Layer"
        System["System (sys: unique_ptr&lt;System&gt;)"]
        TSFrame["TSFrame (Main window)"]
        Document["Document (Per-document state)"]
    end
    
    subgraph "Configuration Storage"
        wxConfig["wxConfig<br/>Registry: HKEY_CURRENT_USER\\Software\\TreeSheets"]
        wxFileConfig["wxFileConfig<br/>TreeSheets.ini in CWD"]
        cfg["sys->cfg: unique_ptr&lt;wxConfigBase&gt;"]
    end
    
    subgraph "Preference Categories"
        UIPrefs["UI Preferences<br/>showtbar, showsbar<br/>defaultfont, defaultmaxcolwidth"]
        BehaviorPrefs["Behavior Preferences<br/>autosave, makebaks, fswatch<br/>zoomscroll, centered<br/>totray, minclose, singletray"]
        AppearancePrefs["Appearance Preferences<br/>roundness (0-6), fastrender<br/>followdarkmode, customcolor<br/>lastcellcolor, lasttextcolor"]
        SearchPrefs["Search Preferences<br/>casesensitivesearch"]
    end
    
    subgraph "Persistence Events"
        Startup["TSApp::OnInit() -> System constructor"]
        SaveTimer["System::TimerStruct::Notify()<br/>every_second_timer"]
        Shutdown["TSApp::OnExit()"]
    end
    
    System --> cfg
    cfg -. "portable=true" .-> wxFileConfig
    cfg -. "portable=false" .-> wxConfig
    
    System --> UIPrefs
    System --> BehaviorPrefs
    System --> AppearancePrefs
    System --> SearchPrefs
    
    TSFrame -. "Read initial UI state" .-> cfg
    Document -. "uses" .-> BehaviorPrefs
    
    Startup --> | "cfg->Read" | cfg
    SaveTimer --> | "cfg->Flush" | cfg
```

**Sources:**
- [src/tsapp.h:76-76]()
- [src/tsframe.h:100-102]()
- [src/system.h:13-13]()
- [src/system.h:65-67]()

---

## Configuration Storage Mechanism

The `System` class initializes configuration storage in its constructor, choosing between platform-native storage and portable file-based storage based on a boolean flag passed from `TSApp::OnInit`.

**Diagram: Storage Initialization Flow**

```mermaid
graph LR
    TSApp["TSApp::OnInit()"]
    SysConstructor["System(bool portable)<br/>constructor"]
    PortableCheck{"portable?"}
    FileConfig["new wxFileConfig<br/>wxGetCwd()+'/TreeSheets.ini'"]
    PlatformConfig["new wxFileConfig<br/>'TreeSheets'"]
    ConfigReady["sys->cfg ready<br/>unique_ptr&lt;wxConfigBase&gt;"]
    ReadPrefs["cfg->Read() calls<br/>Load preferences"]
    
    TSApp --> SysConstructor
    SysConstructor --> PortableCheck
    PortableCheck -->|"true"| FileConfig
    PortableCheck -->|"false"| PlatformConfig
    FileConfig --> ConfigReady
    PlatformConfig --> ConfigReady
    ConfigReady --> ReadPrefs
```

The configuration object is initialized in the `System` constructor [src/system.h:65-67](). If `portable` is true, it uses `wxFileConfig` to save an INI file in the current working directory. Otherwise, it uses the default `wxFileConfig("TreeSheets")` which maps to the Registry on Windows and standard config paths on Unix.

**Sources:**
- [src/tsapp.h:40-47]()
- [src/tsapp.h:76-76]()
- [src/system.h:65-67]()

---

## Preference Categories and Variables

### UI Preferences

UI preferences control the visual presentation and layout of the application interface.

| Preference Variable | Type | Default | Description | Config Key |
|---------------------|------|---------|-------------|------------|
| `defaultfont` | `wxString` | "Lucida Sans Unicode" / "Verdana" | Default font family | `"defaultfont"` |
| `showtoolbar` | `bool` | `true` | Toolbar visibility | `"showtoolbar"` |
| `showstatusbar` | `bool` | `true` | Status bar visibility | `"showstatusbar"` |
| `lefttabs` | `bool` | `true` | Tab placement (left vs top) | `"lefttabs"` |
| `defaultmaxcolwidth` | `int` | `80` | Maximum column width | `"defaultmaxcolwidth"` |
| `roundness` | `int` | `3` | Cell corner roundness (0-6) | `"roundness"` |

**Sources:**
- [src/system.h:3-9]()
- [src/system.h:27-28]()
- [src/system.h:43-44]()
- [src/tsframe.h:100-102]()

### Behavior Preferences

Behavior preferences affect how the application responds to user actions and automated processes.

| Preference Variable | Type | Default | Description | Config Key |
|---------------------|------|---------|-------------|------------|
| `autosave` | `bool` | `true` | Automatic temporary file saving | `"autosave"` |
| `makebaks` | `bool` | `true` | Create .bak files on save | `"makebaks"` |
| `zoomscroll` | `bool` | `false` | Invert mousewheel zoom/scroll | `"zoomscroll"` |
| `centered` | `bool` | `true` | Center documents in view | `"centered"` |
| `fswatch` | `bool` | `true` | Enable file system watching | `"fswatch"` |
| `casesensitivesearch` | `bool` | `true` | Case-sensitive search mode | `"casesensitivesearch"` |
| `totray` | `bool` | `false` | Minimize to system tray | `"totray"` |
| `minclose` | `bool` | `false` | Minimize on close button | `"minclose"` |
| `singletray` | `bool` | `false` | Single-click tray restore | `"singletray"` |

**Sources:**
- [src/system.h:29-40]()
- [src/system.h:78-91]()

---

## Configuration Loading and Saving

The application follows a standard lifecycle for configuration: loading at startup, updating in memory during runtime, and periodic flushing to disk.

**Diagram: Configuration Lifecycle**

```mermaid
sequenceDiagram
    participant App as TSApp::OnInit()
    participant Sys as System constructor
    participant Cfg as sys->cfg (wxConfigBase)
    participant Timer as System::every_second_timer
    
    App->>Sys: new System(portable)
    Sys->>Cfg: cfg->Read("roundness", &roundness)
    Sys->>Cfg: cfg->Read("defaultfont", &defaultfont)
    Sys->>Cfg: cfg->Read("makebaks", &makebaks)
    Note over Sys,Cfg: System loads ~25 preferences
    
    Note over Timer: Every 1000ms (TimerStruct::Notify)
    Timer->>Cfg: cfg->Flush()
```

### Preference Read Operations

Preferences are loaded in the `System` constructor using `wxConfigBase::Read()` methods [src/system.h:72-101](). `TSFrame` also reads UI visibility flags directly from the configuration object during its constructor [src/tsframe.h:100-102]().

### Preference Write Operations

Preferences are updated in the `System` object's members. To ensure data integrity, the `System` class utilizes a periodic timer `every_second_timer` (an instance of `TimerStruct`) that calls `sys->cfg->Flush()` every 1000ms [src/system.h:52-57]().

---

## File History Management

TreeSheets tracks recently opened files using the `wxFileHistory` class [src/tsframe.h:9]().

| Component | Code Entity | Role |
|-----------|-------------|------|
| History Object | `TSFrame::filehistory` | Manages the list of files and UI menu items |
| Menu | `recentmenu` | The sub-menu where files are displayed |

In `TSFrame`, the file history is linked to the menu and initialized during frame construction [src/tsframe.h:149-151]().

**Sources:**
- [src/tsframe.h:9]()
- [src/tsframe.h:149-151]()

---

## Portable Mode vs Normal Mode

TreeSheets supports two configuration storage modes determined by command-line arguments.

**Normal Mode:**
- Uses `wxFileConfig("TreeSheets")` [src/system.h:67]().
- Windows: Registry or standard User Data folder.
- Linux/macOS: Configuration files in standard user paths (XDG layout via `wxStandardPaths::SetFileLayout(wxStandardPathsBase::FileLayout_XDG)` [src/tsapp.h:72]()).

**Portable Mode:**
- Triggered by the `-p` command-line flag in `TSApp::OnInit` [src/tsapp.h:47]().
- Uses `TreeSheets.ini` in the same directory as the executable (`wxGetCwd() + "/TreeSheets.ini"`) [src/system.h:66]().

**Sources:**
- [src/tsapp.h:40-47]()
- [src/tsapp.h:72-76]()
- [src/system.h:65-67]()

---

## Internationalization Configuration

Language preferences are handled during the application initialization in `TSApp::SetupInternationalization` [src/tsapp.h:132-158](). The system attempts to use the default system locale but allows overrides via the `sys->defaultlang` preference loaded from config [src/system.h:76]().

**Diagram: Internationalization Setup**

```mermaid
graph TD
    Setup["TSApp::SetupInternationalization()"]
    Locale["wxUILocale::UseDefault()"]
    Lookup["Add Catalog Lookup Paths<br/>(GetDataPath('translations'))"]
    Trans["new wxTranslations()"]
    LangCheck{"sys->defaultlang?"}
    
    Empty["SetLanguage(wxEmptyString)<br/>AddCatalog('ts')"]
    English["SetLanguage(wxLANGUAGE_UNKNOWN)"]
    Specific["SetLanguage(sys->defaultlang)<br/>AddCatalog('ts')"]
    
    Final["wxTranslations::Set(trans)"]

    Setup --> Locale
    Locale --> Lookup
    Lookup --> Trans
    Trans --> LangCheck
    LangCheck -->|"IsEmpty"| Empty
    LangCheck -->|"en"| English
    LangCheck -->|"Other"| Specific
    Empty --> Final
    English --> Final
    Specific --> Final
```

**Sources:**
- [src/tsapp.h:132-158]()
- [src/tsapp.h:79-79]()
- [src/system.h:11]()
- [src/system.h:76]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/osx/Info.plist

</details>



This document describes the build infrastructure, dependency management, continuous integration, and packaging systems for TreeSheets. The build system uses CMake as the configuration layer, FetchContent for dependency management, GitHub Actions for CI/CD automation, and CPack for multi-platform package generation.

For information about external dependencies themselves (wxWidgets and Lobster), see [Dependencies](#5.2). For platform-specific compilation details, see [Cross-Platform Considerations](#5.5).

## Overview

TreeSheets uses a modern CMake-based build system (minimum version 3.25) that handles:

- **Configuration**: Project settings, compiler flags, and build options via [CMakeLists.txt:1-243]()
- **Dependency Management**: Automatic fetching of wxWidgets 3.3.3 and Lobster v2026.4 via `FetchContent` [CMakeLists.txt:67-86]()
- **Compilation**: Multi-platform support for Windows (x64, ARM64), macOS (Universal Binary), and Linux (x64, ARM64) [.github/workflows/build.yml:12-169]()
- **Packaging**: Platform-specific installers (.deb, .exe, .dmg, .zip) via CPack [CMakeLists.txt:245-281]()
- **CI/CD**: Automated builds and releases through GitHub Actions [.github/workflows/build.yml:1-169]()

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt"]
        Version["TREESHEETS_VERSION<br/>timestamp or github.run_number"]
        Options["Build Options<br/>ENABLE_LOBSTER<br/>ENABLE_CLANG_TIDY<br/>ENABLE_IPO"]
    end
    
    subgraph "Dependency Fetching"
        FetchContent["FetchContent Module"]
        wxDeclare["FetchContent_Declare(wxwidgets)"]
        lobDeclare["FetchContent_Declare(lobster)"]
        wxMake["FetchContent_MakeAvailable(wxwidgets)"]
        lobMake["FetchContent_MakeAvailable(lobster)"]
    end
    
    subgraph "Library Targets"
        lobsterLib["lobster STATIC<br/>VM + compiler + builtins"]
        lobsterImpl["lobster-impl STATIC<br/>TreeSheets script bindings"]
        wxLibs["wx::aui wx::adv<br/>wx::core wx::xml wx::net"]
    end
    
    subgraph "Executable Target"
        TreeSheets["TreeSheets executable"]
        MainCpp["src/main.cpp"]
        StdAfx["target_precompile_headers<br/>src/stdafx.h"]
        Resources["Platform Resources<br/>treesheets.rc<br/>App.icns<br/>Info.plist"]
    end
    
    subgraph "Installation"
        BinDir["TREESHEETS_BINDIR"]
        DocDir["TREESHEETS_DOCDIR"]
        DataDir["TREESHEETS_PKGDATADIR"]
        LocaleDir["Translation Files"]
    end
    
    subgraph "Packaging"
        CPack["CPack Module"]
        DEB["CPACK_GENERATOR=DEB"]
        NSIS["CPACK_GENERATOR=NSIS"]
        ZIP["CPACK_GENERATOR=ZIP"]
        DMG["CPACK_GENERATOR=DragNDrop"]
    end
    
    CMakeLists --> Version
    CMakeLists --> Options
    CMakeLists --> FetchContent
    
    FetchContent --> wxDeclare
    FetchContent --> lobDeclare
    wxDeclare --> wxMake
    lobDeclare --> lobMake
    
    wxMake --> wxLibs
    lobMake --> lobsterLib
    lobsterLib --> lobsterImpl
    
    CMakeLists --> TreeSheets
    MainCpp --> TreeSheets
    TreeSheets --> StdAfx
    Resources --> TreeSheets
    
    wxLibs --> TreeSheets
    lobsterImpl --> TreeSheets
    
    TreeSheets --> BinDir
    TreeSheets --> DocDir
    TreeSheets --> DataDir
    TreeSheets --> LocaleDir
    
    BinDir --> CPack
    DEB --> CPack
    NSIS --> CPack
    ZIP --> CPack
    DMG --> CPack
```

**Sources**: [CMakeLists.txt:1-243](), [.github/workflows/build.yml:1-169]()

## Project Configuration

The root [CMakeLists.txt:1-243]() defines the project structure and all build rules. Key configuration elements:

### Version Management

```cmake
if("${TREESHEETS_VERSION}" STREQUAL "")
    string(TIMESTAMP TREESHEETS_VERSION "%y%m%d.%H%M" UTC)
endif()
```

The version defaults to a UTC timestamp [CMakeLists.txt:7-12]() but is overridden by CI/CD with `github.run_number` for release builds [.github/workflows/build.yml:47](). This version is:
- Embedded as `PACKAGE_VERSION` macro at [CMakeLists.txt:129]()
- Used in macOS bundle properties at [CMakeLists.txt:162]()
- Passed to the project definition at [CMakeLists.txt:17]()

**Sources**: [CMakeLists.txt:5-17](), [CMakeLists.txt:129](), [.github/workflows/build.yml:47]()

### Compiler Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `CMAKE_CXX_STANDARD` | 20 | Modern C++ features [CMakeLists.txt:21]() |
| `CMAKE_EXPORT_COMPILE_COMMANDS` | ON | IDE/tooling support [CMakeLists.txt:22]() |
| `CMAKE_INTERPROCEDURAL_OPTIMIZATION` | TRUE | Enable IPO/LTO [CMakeLists.txt:29]() |
| `CMAKE_MSVC_RUNTIME_LIBRARY` | MultiThreaded | Static runtime on Windows [CMakeLists.txt:41]() |
| GCC flags | `-Wno-array-bounds ...` | Suppress false positives [CMakeLists.txt:47-50]() |

**Sources**: [CMakeLists.txt:21-50]()

### Build Options

User-configurable options control build behavior:

```cmake
option(ENABLE_LOBSTER "Enable Lobster scripting" ON)
option(ENABLE_IPO "Enable interprocedural/link time optimization" ON)
option(ENABLE_CLANG_TIDY "Run clang-tidy linter" OFF)
option(ENABLE_ASAN "Enable AddressSanitizer" OFF)
```

When `ENABLE_LOBSTER` is OFF:
- The `lobster` and `lobster-impl` targets are skipped at [CMakeLists.txt:91-121]()
- `ENABLE_LOBSTER=1` macro is not defined at [CMakeLists.txt:141-143]()
- Used for Windows ARM64 builds due to tinycc limitations at [.github/workflows/build.yml:83]()

**Sources**: [CMakeLists.txt:23-35](), [CMakeLists.txt:91-121](), [.github/workflows/build.yml:83]()

## Dependency Management

TreeSheets uses CMake's `FetchContent` module to automatically download dependencies:

### Dependency Configuration

```mermaid
graph LR
    subgraph "FetchContent_Declare"
        wxDeclare["wxwidgets<br/>github.com/wxWidgets/wxWidgets<br/>v3.3.3"]
        lobDeclare["lobster<br/>github.com/aardappel/lobster<br/>v2026.4"]
    end
    
    subgraph "FetchContent_MakeAvailable"
        wxFetch["Download wxWidgets"]
        lobFetch["Download Lobster"]
    end
    
    subgraph "Build Configuration"
        wxOptions["wxBUILD_SHARED=OFF<br/>wxUSE_WEBVIEW=FALSE<br/>wxUSE_MEDIACTRL=FALSE"]
        lobOptions["LOBSTER_ENGINE=0"]
    end
    
    subgraph "Library Targets Created"
        wxTargets["wx::aui<br/>wx::adv<br/>wx::core<br/>wx::xml<br/>wx::net"]
        lobTarget["lobster STATIC"]
        lobImplTarget["lobster-impl STATIC"]
    end
    
    wxDeclare --> wxFetch
    lobDeclare --> lobFetch
    
    wxFetch --> wxOptions
    lobFetch --> lobOptions
    
    wxOptions --> wxTargets
    lobOptions --> lobTarget
    lobTarget --> lobImplTarget
    
    wxTargets --> TreeSheetsLink["target_link_libraries(TreeSheets)"]
    lobImplTarget --> TreeSheetsLink
```

**Sources**: [CMakeLists.txt:67-86](), [CMakeLists.txt:180-183]()

### wxWidgets Configuration

The wxWidgets dependency is declared with a specific version and hash:

```cmake
FetchContent_Declare(
    wxwidgets
    URL https://github.com/wxWidgets/wxWidgets/releases/download/v3.3.3/wxWidgets-3.3.3.tar.bz2
    URL_HASH SHA256=81b09d6dd9f1ed9301f8c55a968a488d0491f264dc2bab19a7e407ac67009482
    FIND_PACKAGE_ARGS 3.3.3 NAMES wxWidgets
)
```

Unused wxWidgets modules are disabled to reduce build time and binary size at [CMakeLists.txt:54-65](). The build links against five components at [CMakeLists.txt:183]():
- `wx::aui` - Advanced User Interface (tab notebook)
- `wx::adv` - Advanced controls
- `wx::core` - Core GUI framework
- `wx::xml` - XML parsing
- `wx::net` - Network functionality

**Sources**: [CMakeLists.txt:71-77](), [CMakeLists.txt:183]()

### Lobster Integration

When `ENABLE_LOBSTER` is ON, the Lobster scripting engine is fetched (v2026.4) and compiled as a static library:

1. **lobster**: Core VM and compiler at [CMakeLists.txt:92-116]()
   - FlatBuffers parser (`idl_parser.cpp`, `util.cpp`) [CMakeLists.txt:93-95]()
   - Lobster VM (`vm.cpp`, `vmdata.cpp`) [CMakeLists.txt:101-102]()
   - TinyCC binding (`tccbind.cpp`, `libtcc.c`) [CMakeLists.txt:103-104]()
   - Windows-only: StackWalker for debugging at [CMakeLists.txt:105-109]()

2. **lobster-impl**: TreeSheets script bindings at [CMakeLists.txt:119-120]()
   - Contains `src/lobster_impl.cpp` implementation
   - Links against `lobster` to access the VM

**Sources**: [CMakeLists.txt:79-86](), [CMakeLists.txt:91-121]()

## Target Configuration

### TreeSheets Executable

```cmake
add_executable(TreeSheets src/main.cpp src/stdafx.cpp)
target_compile_definitions(TreeSheets PRIVATE "PACKAGE_VERSION=\"${TREESHEETS_VERSION}\"")
target_precompile_headers(TreeSheets PUBLIC src/stdafx.h)
```

**Compile Definitions**:
- `PACKAGE_VERSION` - Project version string [CMakeLists.txt:129]()
- `ENABLE_LOBSTER=1` - Conditional compilation [CMakeLists.txt:142]()
- `TREESHEETS_PKGDATADIR`, `TREESHEETS_DOCDIR` - Linux-specific paths [CMakeLists.txt:199-200]()

**Sources**: [CMakeLists.txt:125-143](), [CMakeLists.txt:199-200]()

### Platform Resources

- **macOS**: Bundle properties and `Info.plist` template [CMakeLists.txt:158-167](), [platform/osx/Info.plist:1-63]()
- **Windows**: Resource file `platform/win/treesheets.rc` [CMakeLists.txt:169-170]()

**Sources**: [CMakeLists.txt:158-175](), [platform/osx/Info.plist:1-63]()

## CI/CD Pipeline

The GitHub Actions workflow at [.github/workflows/build.yml:1-169]() implements a matrix build strategy:

### Build Matrix

| Job | OS | Architecture | Key Flags |
|-----|----|--------------|-----------|
| `build-linux` | `ubuntu-latest` | x64 | `-DwxBUILD_SHARED=OFF` |
| `build-linux` | `ubuntu-24.04-arm` | arm64 | Native ARM build |
| `build-windows` | `windows-latest` | x64 | `-A x64` |
| `build-windows` | `windows-11-vs2026-arm` | arm64 | `-A ARM64 -DENABLE_LOBSTER=OFF` |
| `build-mac` | `macos-latest` | Universal | `arm64;x86_64` |

**Sources**: [.github/workflows/build.yml:12-169]()

### Workflow Steps

1. **Environment Setup**: Install dependencies like `libgtk-3-dev` and OpenGL on Linux [.github/workflows/build.yml:32-37]()
2. **Caching**: Uses `actions/cache@v5` for `_build/_deps` (Linux/Mac) or `_build` (Windows) to speed up subsequent builds [.github/workflows/build.yml:26-31](), [.github/workflows/build.yml:88-93]()
3. **Build & Package**: Executes `cmake --build _build --target package` to create installers [.github/workflows/build.yml:49](), [.github/workflows/build.yml:106]()
4. **Release**: Automatically creates a GitHub Release on pushes to master [.github/workflows/build.yml:54-62]()

**Sources**: [.github/workflows/build.yml:24-70]()

## Packaging and Installation

### CPack Generators

CPack generates platform-specific installers [CMakeLists.txt:245-281] (not shown in snippet but referenced in workflow):
- **Linux**: `DEB` packages [.github/workflows/build.yml:62]()
- **Windows**: `NSIS` for installers and `ZIP` for portable versions [.github/workflows/build.yml:115]()
- **macOS**: `DragNDrop` (DMG) disk images [.github/workflows/build.yml:160]()

### Installation Paths

The installation layout varies by platform to follow conventions:

| Platform | Binary | Resources/Data |
|----------|--------|----------------|
| **Linux (FHS)** | `/usr/bin` | `/usr/share/treesheets` |
| **macOS Bundle** | `TreeSheets.app/Contents/MacOS` | `TreeSheets.app/Contents/Resources` |
| **Windows/Portable**| `.` | `.` |

**Sources**: [CMakeLists.txt:189-202](), [.github/workflows/build.yml:41-42]()

## Development Workflow

### Local Build Commands

1. **Clone**: `git clone https://github.com/aardappel/treesheets` [README.md:63]()
2. **Configure**: `cmake -S . -B _build -DCMAKE_BUILD_TYPE=Release` [README.md:76]()
3. **Build**: `cmake --build _build -j` [README.md:79]()
4. **Install**: `cmake --install _build` [README.md:80]()
5. **Package**: `cmake --build _build --target package -j` [README.md:77]()

### Contributing

Contributors are encouraged to follow the "non-redundant" style of the codebase [README.md:84-90](). Pull requests are validated by the CI pipeline across all supported platforms.

**Sources**: [README.md:55-98]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .clang-tidy
- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/osx/Info.plist

</details>



This document describes the CMake-based build system configuration for TreeSheets, including compiler settings, build options, dependency management, and platform-specific configurations. For information about the CI/CD pipeline and automated builds, see page 5.3. For details about external dependencies, see page 5.2.

## Overview

TreeSheets uses CMake (minimum version 3.25) as its build system to enable cross-platform compilation and CPack for packaging [CMakeLists.txt:1-17](). The build configuration supports Windows, macOS, and Linux platforms with optional Lobster scripting support, automated dependency fetching via `FetchContent`, and integration with GitHub Actions CI/CD.

**CMake Build System Architecture**

```mermaid
graph TB
    subgraph "CMakeLists.txt Project Configuration"
        ["cmake_minimum_required(VERSION 3.25)"]
        ["TREESHEETS_VERSION variable"]
        ["project(TreeSheets VERSION)"]
        ["CMAKE_CXX_STANDARD 20"]
        ["ENABLE_LOBSTER<br/>ENABLE_CLANG_TIDY<br/>TREESHEETS_RELOCATABLE_INSTALLATION"]
    end
    
    subgraph "include(FetchContent) Dependencies"
        ["FetchContent_Declare(wxwidgets)"]
        ["FetchContent_Declare(lobster)"]
        ["FetchContent_MakeAvailable()"]
    end
    
    subgraph "ENABLE_LOBSTER Static Libraries"
        ["add_library(lobster STATIC)"]
        ["add_library(lobster-impl STATIC)"]
    end
    
    subgraph "TreeSheets Executable"
        ["add_executable(TreeSheets src/main.cpp)"]
        ["target_precompile_headers(src/stdafx.h)"]
        ["PACKAGE_VERSION<br/>ENABLE_LOBSTER"]
        ["wx::core wx::aui wx::adv<br/>wx::xml wx::net lobster-impl"]
    end
    
    subgraph "install() Rules"
        ["TREESHEETS_BINDIR<br/>TREESHEETS_DOCDIR<br/>TREESHEETS_PKGDATADIR"]
        ["install(TARGETS TreeSheets)"]
        ["install(DIRECTORY TS/docs TS/images TS/scripts)"]
    end
    
    subgraph "include(CPack) Packaging"
        ["CPACK_GENERATOR<br/>CPACK_DEBIAN_*<br/>CPACK_NSIS_*"]
        ["include(CPack)"]
    end
```

Sources: [CMakeLists.txt:1-35](), [CMakeLists.txt:52-86](), [CMakeLists.txt:91-127](), [CMakeLists.txt:178-202]()

## CMake Configuration Structure

The main build configuration is defined in `CMakeLists.txt` with several key sections:

**Project Configuration**

The project is configured with a timestamp-based version that can be overridden:

- If `TREESHEETS_VERSION` is not set, generates a timestamp in format `%y%m%d.%H%M` UTC [CMakeLists.txt:7-9]().
- Project metadata includes description and homepage URL [CMakeLists.txt:14-17]().
- Uses C++20 standard via `CMAKE_CXX_STANDARD` [CMakeLists.txt:21]().
- Enables compile command export for IDE integration via `CMAKE_EXPORT_COMPILE_COMMANDS` [CMakeLists.txt:22]().
- Supports Interprocedural Optimization (IPO/LTO) via the `ENABLE_IPO` option [CMakeLists.txt:24-33]().

**CMake Configuration Flow**

```mermaid
flowchart TD
    ["cmake_minimum_required"] --> CheckVersion{{"TREESHEETS_VERSION?"}}
    CheckVersion -->|"Not set"| ["string(TIMESTAMP timestamp)"]
    CheckVersion -->|"Set"| ["project(TreeSheets)"]
    ["string(TIMESTAMP timestamp)"] --> ["project(TreeSheets)"]
    
    ["project(TreeSheets)"] --> ["CMAKE_CXX_STANDARD 20<br/>CMAKE_EXPORT_COMPILE_COMMANDS ON"]
    
    ["CMAKE_CXX_STANDARD 20<br/>CMAKE_EXPORT_COMPILE_COMMANDS ON"] --> CompilerCheck{{"Compiler?"}}
    CompilerCheck -->|"if(MSVC)"| ["CMAKE_MSVC_RUNTIME_LIBRARY<br/>wxBUILD_USE_STATIC_RUNTIME<br/>wxBUILD_SHARED OFF"]
    CompilerCheck -->|"if(CMAKE_COMPILER_IS_GNUCXX)"| ["CMAKE_CXX_FLAGS+=<br/>-Wno-array-bounds..."]
    
    ["CMAKE_MSVC_RUNTIME_LIBRARY<br/>wxBUILD_USE_STATIC_RUNTIME<br/>wxBUILD_SHARED OFF"] --> ["include(FetchContent)"]
    ["CMAKE_CXX_FLAGS+=<br/>-Wno-array-bounds..."] --> ["include(FetchContent)"]
    
    ["include(FetchContent)"] --> ["FetchContent_Declare(wxwidgets<br/>URL v3.3.3)"]
    ["FetchContent_Declare(wxwidgets<br/>URL v3.3.3)"] --> EnableLobsterCheck{{"if(ENABLE_LOBSTER)?"}}
    EnableLobsterCheck -->|"Yes"| ["FetchContent_Declare(lobster<br/>URL v2026.4)"]
    EnableLobsterCheck -->|"No"| ["FetchContent_MakeAvailable"]
    ["FetchContent_Declare(lobster<br/>URL v2026.4)"] --> ["FetchContent_MakeAvailable"]
    
    ["FetchContent_MakeAvailable"] --> ClangTidyCheck{{"if(ENABLE_CLANG_TIDY)?"}}
    ClangTidyCheck -->|"Yes"| ["set_target_properties(TreeSheets<br/>PROPERTIES CXX_CLANG_TIDY clang-tidy)"]
    ClangTidyCheck -->|"No"| BuildLibsCheck{{"if(ENABLE_LOBSTER)?"}}
    ["set_target_properties(TreeSheets<br/>PROPERTIES CXX_CLANG_TIDY clang-tidy)"] --> BuildLibsCheck
    
    BuildLibsCheck -->|"Yes"| ["add_library(lobster STATIC)<br/>add_library(lobster-impl STATIC)"]
    BuildLibsCheck -->|"No"| ["add_executable(TreeSheets)"]
    ["add_library(lobster STATIC)<br/>add_library(lobster-impl STATIC)"] --> ["add_executable(TreeSheets)"]
    
    ["add_executable(TreeSheets)"] --> PlatformProps{{"Platform?"}}
    PlatformProps -->|"if(APPLE)"| ["MACOSX_BUNDLE TRUE<br/>MACOSX_BUNDLE_INFO_PLIST"]
    PlatformProps -->|"if(WIN32)"| ["WIN32_EXECUTABLE TRUE<br/>target_sources(treesheets.rc)"]
    
    ["MACOSX_BUNDLE TRUE<br/>MACOSX_BUNDLE_INFO_PLIST"] --> ["target_precompile_headers"]
    ["WIN32_EXECUTABLE TRUE<br/>target_sources(treesheets.rc)"] --> ["target_precompile_headers"]
    
    ["target_precompile_headers"] --> ["target_compile_definitions"]
    ["target_compile_definitions"] --> ["target_link_libraries"]
```

Sources: [CMakeLists.txt:1-17](), [CMakeLists.txt:21-50](), [CMakeLists.txt:69-86](), [CMakeLists.txt:91-121](), [CMakeLists.txt:125-166]()

## Build Options and Variables

Several CMake options control the build behavior:

| CMake Variable | Type | Default | Description | File Reference |
|----------------|------|---------|-------------|----------------|
| `ENABLE_LOBSTER` | OPTION | ON | Enable Lobster scripting engine integration | [CMakeLists.txt:23]() |
| `ENABLE_IPO` | OPTION | ON | Enable interprocedural/link time optimization | [CMakeLists.txt:24]() |
| `ENABLE_CLANG_TIDY` | OPTION | OFF | Run clang-tidy linter during build | [CMakeLists.txt:34]() |
| `ENABLE_ASAN` | OPTION | OFF | Enable AddressSanitizer | [CMakeLists.txt:35]() |
| `TREESHEETS_RELOCATABLE_INSTALLATION` | OPTION | OFF | Install data relative to binary (Linux/BSD only) | [CMakeLists.txt:190]() |
| `TREESHEETS_VERSION` | Variable | Timestamp | Version string, defaults to UTC timestamp | [CMakeLists.txt:5-9]() |
| `CMAKE_CXX_STANDARD` | Setting | 20 | C++ language standard | [CMakeLists.txt:21]() |
| `CMAKE_MSVC_RUNTIME_LIBRARY` | Setting | Static | Static MSVC runtime linking | [CMakeLists.txt:41]() |
| `wxBUILD_SHARED` | Setting | OFF | Disable wxWidgets shared libraries (MSVC default) | [CMakeLists.txt:43]() |

**Version Configuration**

The `TREESHEETS_VERSION` variable can be set externally (e.g., by CI via `-DTREESHEETS_VERSION=${{ github.run_number }}`) or defaults to a UTC timestamp [CMakeLists.txt:5-12, .github/workflows/build.yml:47, 103](). The version is passed to `project()` and used in the `PACKAGE_VERSION` preprocessor definition [CMakeLists.txt:17, 129]().

**Compiler-Specific Settings**

- **MSVC** (`if(MSVC)`): Sets `CMAKE_MSVC_RUNTIME_LIBRARY` to `MultiThreaded$<$<CONFIG:Debug>:Debug>` for static runtime linking and forces `wxBUILD_USE_STATIC_RUNTIME` [CMakeLists.txt:40-43](). It also disables specific warnings like `wd4244` (int to float conversion) and `wd4996` (deprecated functions) [CMakeLists.txt:135-138]().
- **GCC** (`if(CMAKE_COMPILER_IS_GNUCXX)`): Suppresses false positive warnings like `-Wno-array-bounds`, `-Wno-stringop-overflow`, and `-Wno-maybe-uninitialized` [CMakeLists.txt:47-50]().
- **AddressSanitizer**: Enabled via `ENABLE_ASAN`, using `/fsanitize=address` on MSVC or `-fsanitize=address -fno-omit-frame-pointer` on other compilers [CMakeLists.txt:149-156]().

**Clang-Tidy Integration**

When `ENABLE_CLANG_TIDY` is enabled, the build sets the `CXX_CLANG_TIDY` target property for the TreeSheets executable [CMakeLists.txt:145-147]().

**Lobster Scripting Option**

The `ENABLE_LOBSTER` option controls Lobster scripting integration. If enabled, it fetches the Lobster repository at version `v2026.4` [CMakeLists.txt:80-84](), defines `ENABLE_LOBSTER=1` for the preprocessor [CMakeLists.txt:141-143](), and links the `lobster-impl` library [CMakeLists.txt:180-182]().

Sources: [CMakeLists.txt:5-50](), [CMakeLists.txt:79-86](), [CMakeLists.txt:129-156](), [CMakeLists.txt:180-182]()

## Platform-Specific Configuration

The build system handles platform differences through conditional compilation and installation paths:

**Windows Configuration**

- Adds `platform/win/treesheets.rc` for application resources (icons, version info) [CMakeLists.txt:169-170]().
- Sets `WIN32_EXECUTABLE` property to TRUE to create a GUI application without a console window [CMakeLists.txt:171-173]().
- Conditionally includes `StackWalker` sources from the Lobster source directory for crash reporting on Windows [CMakeLists.txt:105-109]().
- Uses `Visual Studio 18 2026` generator in CI [build.yml:99]().
- Links against `imm32` for Input Method Editor support [CMakeLists.txt:174]().

**macOS Configuration**

`set_target_properties(TreeSheets PROPERTIES ...)` configures the `.app` bundle [CMakeLists.txt:158-167]():

| Property | Value | Description |
|----------|-------|-------------|
| `MACOSX_BUNDLE` | TRUE | Create macOS application bundle structure |
| `MACOSX_BUNDLE_BUNDLE_NAME` | `${CMAKE_PROJECT_NAME}` | Display name of the application |
| `MACOSX_BUNDLE_GUI_IDENTIFIER` | `com.strlen.TreeSheets` | Bundle identifier for OS services |
| `MACOSX_BUNDLE_ICON_FILE` | `App.icns` | Resource file containing application icons |
| `MACOSX_BUNDLE_INFO_PLIST` | `${CMAKE_SOURCE_DIR}/platform/osx/Info.plist` | Bundle metadata template [platform/osx/Info.plist:1-63]() |

Sources: [CMakeLists.txt:105-109](), [CMakeLists.txt:158-175](), [platform/osx/Info.plist:1-63]()

**Linux Configuration**

TreeSheets supports FHS-compliant installations or relocatable installations via `TREESHEETS_RELOCATABLE_INSTALLATION` [CMakeLists.txt:189-191]().

For standard FHS installations:
- Uses `GNUInstallDirs` for standard system paths [CMakeLists.txt:194]().
- Defines variables like `TREESHEETS_BINDIR`, `TREESHEETS_DOCDIR`, and `TREESHEETS_PKGDATADIR` based on standard install directories [CMakeLists.txt:196-200]().

## Library Dependencies and Linking

TreeSheets manages its dependencies via `FetchContent`:

**Dependency Versions**
- **wxWidgets**: `v3.3.3` [CMakeLists.txt:71-76]().
- **Lobster**: `v2026.4` [CMakeLists.txt:80-84]().

**Library Build Configuration**

The build excludes unused wxWidgets components to reduce binary size, such as `wxUSE_WEBVIEW`, `wxUSE_STC`, `wxUSE_RIBBON`, and `wxUSE_MEDIACTRL` [CMakeLists.txt:54-65]().

When `ENABLE_LOBSTER` is ON, the following libraries are defined:

1.  **lobster**: A static library containing the Lobster VM (`vm.cpp`), compiler (`compiler.cpp`), flatbuffers support, and TinyCC integration (`libtcc.c`) [CMakeLists.txt:91-115]().
2.  **lobster-impl**: A static library providing the bridge between TreeSheets and Lobster, compiled from `src/lobster_impl.cpp` [CMakeLists.txt:119-120]().

**Linking**

The TreeSheets executable links against the following wxWidgets components: `aui`, `adv`, `core`, `xml`, and `net` [CMakeLists.txt:183](). It uses precompiled headers via `src/stdafx.h` to speed up compilation [CMakeLists.txt:177]().

Sources: [CMakeLists.txt:54-65](), [CMakeLists.txt:69-86](), [CMakeLists.txt:91-121](), [CMakeLists.txt:177-183]()

## CI/CD Integration

The `.github/workflows/build.yml` file defines the automated build matrix:
- **Linux**: Builds for x64 (Ubuntu Latest) and ARM64 (Ubuntu 24.04 ARM) [build.yml:12-21](). It installs required dependencies like `libgtk-3-dev` and OpenGL [build.yml:34-37]().
- **Windows**: Builds for x64 and ARM64 [build.yml:72-83](). Note that Lobster is explicitly disabled for Windows ARM64 builds (`-DENABLE_LOBSTER=OFF`) due to TinyCC limitations on that platform [build.yml:83]().
- **macOS**: Builds a universal binary (`arm64;x86_64`) targeting macOS 10.15 [build.yml:130-149]().

Sources: [.github/workflows/build.yml:12-21](), [.github/workflows/build.yml:34-37](), [.github/workflows/build.yml:72-83](), [.github/workflows/build.yml:130-149]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/osx/Info.plist

</details>



## Purpose and Scope

This document explains TreeSheets' external dependencies and their integration into the build system. It covers the use of CMake's `FetchContent` module to automatically manage wxWidgets and Lobster, dependency versioning strategy, and platform-specific requirements. TreeSheets aims for a "zero-dependency" manual setup by automating the retrieval and compilation of its primary libraries during the build process.

---

## Dependency Overview

TreeSheets relies on two primary external frameworks, managed via `FetchContent` in the root `CMakeLists.txt`. The build system prefers static linking to ensure that the distributed binaries are portable and self-contained.

| Dependency | Version | Required | Purpose | Source |
|------------|---------|----------|---------|--------|
| **wxWidgets** | v3.3.3 | Yes | Cross-platform GUI framework, event handling, and XML/Network utilities | [CMakeLists.txt:71-75]() |
| **Lobster** | v2026.4 | No | Embedded scripting language runtime for programmatic document manipulation | [CMakeLists.txt:79-86]() |

**Sources:** [CMakeLists.txt:69-75](), [CMakeLists.txt:79-86]()

---

## Dependency Fetch Architecture

The following diagram illustrates the data flow from remote repositories to the final `TreeSheets` executable target using the `FetchContent` module.

### Dependency Integration Flow
```mermaid
graph TD
    subgraph "Remote_Sources"
        ["wxWidgets GitHub<br/>(URL: v3.3.3.tar.bz2)"]
        ["Lobster GitHub<br/>(Tag: v2026.4)"]
    end

    subgraph "CMake_FetchContent"
        ["FetchContent_Declare"]
        ["FetchContent_MakeAvailable"]
    end

    subgraph "Local_Build_Artifacts"
        ["wx::aui, wx::adv, wx::core, wx::xml, wx::net"]
        ["lobster (Static Lib)"]
        ["lobster-impl (Static Lib)"]
    end

    subgraph "Final_Binary"
        ["TreeSheets Executable"]
    end

    "Remote_Sources" --> "FetchContent_Declare"
    "FetchContent_Declare" --> "FetchContent_MakeAvailable"
    
    "FetchContent_MakeAvailable" --> "wx::aui, wx::adv, wx::core, wx::xml, wx::net"
    "FetchContent_MakeAvailable" --> "lobster (Static Lib)"
    "lobster (Static Lib)" --> "lobster-impl (Static Lib)"
    
    "wx::aui, wx::adv, wx::core, wx::xml, wx::net" --> "TreeSheets Executable"
    "lobster-impl (Static Lib)" --> "TreeSheets Executable"
```

**Sources:** [CMakeLists.txt:69-86](), [CMakeLists.txt:180-183]()

---

## wxWidgets Integration

### Configuration and Fetching
wxWidgets was recently updated from v3.3.2 to **v3.3.3** [CMakeLists.txt:73-75](). It is fetched via a specific release archive and verified with a SHA256 hash to ensure build integrity [CMakeLists.txt:74]().

On Windows (MSVC), the build is forced to use static linking for both the wxWidgets libraries and the C++ runtime (`MultiThreaded` or `MultiThreadedDebug`) via `CMAKE_MSVC_RUNTIME_LIBRARY` and `wxBUILD_USE_STATIC_RUNTIME` [CMakeLists.txt:40-44]().

### Feature Stripping
To minimize binary size, several unused wxWidgets modules are explicitly disabled during the build configuration:
* `wxUSE_WEBVIEW`, `wxUSE_STC`, `wxUSE_RIBBON`, `wxUSE_PROPGRID`, `wxUSE_RICHTEXT`, `wxUSE_MEDIACTRL` are set to `FALSE` [CMakeLists.txt:56-61]().
* `wxUSE_HTML` and `wxUSE_WXHTML_HELP` are disabled when building with static libraries (`NOT wxBUILD_SHARED`) [CMakeLists.txt:62-65]().

### Linked Modules
TreeSheets utilizes specific modules of the wxWidgets framework:
* `wx::aui`: Manages the multi-document tab interface [CMakeLists.txt:183]().
* `wx::adv`: Provides advanced UI controls [CMakeLists.txt:183]().
* `wx::core`: Basic GUI elements and event loop [CMakeLists.txt:183]().
* `wx::xml`: Handles XML parsing for various import/export formats [CMakeLists.txt:183]().
* `wx::net`: Supports networking features [CMakeLists.txt:183]().

**Sources:** [CMakeLists.txt:40-75](), [CMakeLists.txt:183]()

---

## Lobster Scripting Integration

### Conditional Build
Lobster support is optional and controlled by the `ENABLE_LOBSTER` CMake option (defaulting to `ON`) [CMakeLists.txt:23](). When enabled, the `ENABLE_LOBSTER=1` definition is passed to the compiler [CMakeLists.txt:142]().

The Lobster version was updated from v2026.1 to **v2026.4** [CMakeLists.txt:82](). On Windows ARM64, Lobster is explicitly disabled in CI because the underlying `tinycc` (TCC) component does not yet fully support that architecture [.github/workflows/build.yml:83]().

### Library Structure
The Lobster integration is manually defined in the TreeSheets build script. The `lobster` static library target includes the VM, compiler, and FlatBuffers dependencies (located in `dev/external/flatbuffers`) [CMakeLists.txt:91-104]().

### StackWalker (Windows Only)
For Windows builds, the Lobster library includes the `StackWalker` library (specifically `StackWalker.cpp` and `StackWalkerHelpers.cpp`) to provide detailed call stacks in the event of a crash [CMakeLists.txt:105-109]().

### Code Entity Mapping: Lobster Integration
```mermaid
graph LR
    subgraph "TreeSheets_Targets"
        ["TreeSheets Executable"]
        ["lobster-impl (Static Lib)"]
    end

    subgraph "Lobster_Source_Files"
        ["src/lobster_impl.cpp"]
        ["dev/src/vm.cpp"]
        ["dev/src/compiler.cpp"]
        ["dev/external/libtcc/libtcc.c"]
        ["dev/include/StackWalker/StackWalker.cpp"]
    end

    "TreeSheets Executable" -->|"target_link_libraries"| "lobster-impl (Static Lib)"
    "lobster-impl (Static Lib)" -->|"add_library"| "src/lobster_impl.cpp"
    "lobster-impl (Static Lib)" -->|"target_link_libraries"| "dev/src/vm.cpp"
    "dev/src/vm.cpp" -->|"uses"| "dev/external/libtcc/libtcc.c"
    "dev/src/vm.cpp" -->|"includes (Win32)"| "dev/include/StackWalker/StackWalker.cpp"
```

**Sources:** [CMakeLists.txt:91-121](), [CMakeLists.txt:180-182](), [.github/workflows/build.yml:83]()

---

## Platform-Specific System Dependencies

While `FetchContent` handles the primary libraries, certain platform-specific system dependencies must be present on the host system, particularly for Linux builds.

### Linux (GTK/OpenGL)
Linux builds require development headers for GTK3 (`libgtk-3-dev`) and OpenGL (`mesa-common-dev`, `libgl1-mesa-dev`), which are installed via the system package manager during the CI process [.github/workflows/build.yml:34-37]().

### macOS
The macOS build targets a minimum system version (10.15) via `LSMinimumSystemVersion` in `Info.plist` [platform/osx/Info.plist:52-53](). The build system also configures the bundle name, version, and icon using `MACOSX_BUNDLE` properties [CMakeLists.txt:158-167]().

---

## Build Cache Management

To optimize build times in CI/CD environments, TreeSheets caches the `_build/_deps` directory (or the entire `_build` folder depending on the platform). This prevents re-downloading and re-compiling wxWidgets and Lobster on every commit unless `CMakeLists.txt` is modified.

**Sources:** [.github/workflows/build.yml:26-31](), [.github/workflows/build.yml:88-93](), [.github/workflows/build.yml:140-145]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/osx/Info.plist

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for TreeSheets, implemented using GitHub Actions. The pipeline automatically builds, tests, and packages TreeSheets for all supported platforms whenever code is pushed to the master branch or pull requests are created. This document covers workflow triggers, build matrix configuration (including Windows ARM64 support), caching strategies, and artifact management.

For information about the underlying CMake build configuration, see Build Configuration. For details about package generation formats, see Packaging.

---

## Workflow Architecture

The CI/CD pipeline is defined in [.github/workflows/build.yml:1-169]() and consists of three parallel build jobs that target different operating system families. Each job is responsible for building, packaging, and publishing artifacts for its respective platform(s).

### Workflow Trigger Diagram

Title: GitHub Actions Workflow Execution Flow
```mermaid
graph TB
    subgraph "GitHub_Events"
        PushMaster["git push to master"]
        PullRequest["Pull Request to master"]
    end
    
    subgraph "Workflow_Dispatch"
        CIWorkflow["CI Workflow<br/>.github/workflows/build.yml"]
    end
    
    subgraph "Parallel_Jobs"
        BuildLinux["build-linux<br/>(x64, arm64)"]
        BuildWindows["build-windows<br/>(x64, arm64)"]
        BuildMac["build-mac<br/>(Universal Binary)"]
    end
    
    subgraph "Output_Handling"
        Release["GitHub Release<br/>Tag: run_number"]
        Artifacts["PR Artifacts<br/>Testing Builds"]
    end
    
    PushMaster --> CIWorkflow
    PullRequest --> CIWorkflow
    
    CIWorkflow --> BuildLinux
    CIWorkflow --> BuildWindows
    CIWorkflow --> BuildMac
    
    BuildLinux -->|"if push"| Release
    BuildWindows -->|"if push"| Release
    BuildMac -->|"if push"| Release
    
    BuildLinux -->|"if PR"| Artifacts
    BuildWindows -->|"if PR"| Artifacts
    BuildMac -->|"if PR"| Artifacts
```

Sources: [.github/workflows/build.yml:3-10](), [.github/workflows/build.yml:54-62](), [.github/workflows/build.yml:107-115](), [.github/workflows/build.yml:152-160]()

---

## Trigger Conditions

The CI workflow is configured to run automatically on two types of events:

| Event Type | Branches | Behavior |
|------------|----------|----------|
| `push` | `master` | Full build, package generation, and release creation with GitHub Release tagged by `run_number` |
| `pull_request` | targeting `master` | Full build and package generation, artifacts uploaded for manual testing |

The distinction between push and pull request events determines the artifact handling strategy. Push events to master trigger the release creation flow [.github/workflows/build.yml:54-62](), while pull requests only upload artifacts for testing [.github/workflows/build.yml:63-68]().

Sources: [.github/workflows/build.yml:3-10]()

---

## Build Matrix

The pipeline uses a comprehensive build matrix to ensure TreeSheets runs on all major desktop platforms and architectures. Each job uses GitHub Actions' strategy matrix to define platform-specific configurations.

Title: Build Matrix Architecture and Platform Targets
```mermaid
graph TB
    subgraph "Linux_Builds"
        LinuxX64["ubuntu-latest<br/>arch: x64<br/>Output: .deb"]
        LinuxARM["ubuntu-24.04-arm<br/>arch: arm64<br/>Output: .deb"]
    end
    
    subgraph "Windows_Builds"
        WinX64["windows-latest<br/>arch: x64<br/>extra_flags: -A x64<br/>Output: .exe, .zip"]
        WinARM["windows-11-vs2026-arm<br/>arch: arm64<br/>extra_flags: -A ARM64 -DENABLE_LOBSTER=OFF<br/>Output: .exe, .zip"]
    end
    
    subgraph "macOS_Build"
        MacUniversal["macos-latest<br/>Universal Binary<br/>arm64 + x86_64<br/>Output: .dmg"]
    end
    
    subgraph "CMake_Configuration"
        CMakeBuild["cmake -S . -B _build"]
    end
    
    LinuxX64 --> CMakeBuild
    LinuxARM --> CMakeBuild
    WinX64 --> CMakeBuild
    WinARM --> CMakeBuild
    MacUniversal --> CMakeBuild
```

### Platform-Specific Matrix Configuration

**Linux Matrix** [.github/workflows/build.yml:15-21]():
- **x64**: Uses `ubuntu-latest`.
- **arm64**: Uses `ubuntu-24.04-arm`.

**Windows Matrix** [.github/workflows/build.yml:76-83]():
- **x64**: Uses `windows-latest` with `-A x64` architecture flag.
- **arm64**: Uses `windows-11-vs2026-arm` runner with `-A ARM64`. 

**macOS Configuration** [.github/workflows/build.yml:131-135]():
- Single job on `macos-latest`.
- Builds universal binary with both `arm64` and `x86_64` architectures [.github/workflows/build.yml:149]().
- Minimum deployment target: macOS 10.15 [.github/workflows/build.yml:135]().

**Note on Windows ARM64:** The ARM64 build for Windows specifically uses the **Visual Studio 2026** environment on the `windows-11-vs2026-arm` runner [.github/workflows/build.yml:82](). Lobster scripting is disabled (`-DENABLE_LOBSTER=OFF`) for this target because TinyCC currently does not fully support Windows on ARM [.github/workflows/build.yml:83]().

Sources: [.github/workflows/build.yml:15-21](), [.github/workflows/build.yml:76-83](), [.github/workflows/build.yml:131-135](), [.github/workflows/build.yml:149]()

---

## Build Job Details

### Linux Build Job (`build-linux`)

Title: Linux Build and Package Sequence
```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Cache as "Build Cache"
    participant APT as "APT Package Manager"
    participant CMake as "CMake"
    participant CPack as "CPack"
    participant Release as "GitHub Release"
    
    GHA->>GHA: "actions/checkout@v6"
    GHA->>Cache: "Restore _build/_deps"
    Note over Cache: "Key: os-arch-cmake-03-build-hash"
    
    GHA->>APT: "apt-get update"
    GHA->>APT: "install mesa-common-dev, libgl1-mesa-dev"
    GHA->>APT: "install libgtk-3-dev"
    
    GHA->>CMake: "cmake -S . -B _build"
    Note over CMake: "DCMAKE_INSTALL_PREFIX=/usr"
    Note over CMake: "DwxBUILD_SHARED=OFF"
    Note over CMake: "DTREESHEETS_VERSION=run_number"
    
    CMake->>CMake: "Configure build system"
    CMake->>CMake: "Fetch wxWidgets, Lobster"
    
    GHA->>CMake: "cmake --build _build --target package -j4"
    CMake->>CPack: "Generate package"
    CPack-->>GHA: "treesheets_*:*.deb"
    
    GHA->>GHA: "Remove epoch from filename"
    Note over GHA: "treesheets_2:123.deb → treesheets_123.deb"
    
    alt Push to master
        GHA->>Release: "Create/update release (tag: run_number)"
        GHA->>Release: "Upload .deb artifact"
    else Pull request
        GHA->>GHA: "Upload artifact (linux-builds-arch)"
    end
```

**Steps:**

1. **Checkout** [.github/workflows/build.yml:25](): Clone repository using `actions/checkout@v6`.
2. **Cache Restoration** [.github/workflows/build.yml:26-31](): Restore `_build/_deps` directory containing fetched dependencies.
3. **System Dependencies** [.github/workflows/build.yml:32-37](): Install OpenGL development libraries and GTK 3 development libraries.
4. **CMake Configuration** [.github/workflows/build.yml:38-47](): Configure build with `CMAKE_BUILD_TYPE=Release` and set version to `run_number`.
5. **Build and Package** [.github/workflows/build.yml:48-49](): Execute `cmake --build _build --target package -j4`.
6. **Filename Cleanup** [.github/workflows/build.yml:50-53](): Remove Debian epoch prefix from filename.

Sources: [.github/workflows/build.yml:12-70](), [CMakeLists.txt:125-127]()

---

### Windows Build Job (`build-windows`)

The Windows build job [.github/workflows/build.yml:72-129]() supports both x64 and ARM64.

**Key Differences:**

| Aspect | x64 | ARM64 |
|--------|-------|---------|
| Runner | `windows-latest` | `windows-11-vs2026-arm` |
| Generator | `Visual Studio 18 2026` | `Visual Studio 18 2026` |
| Arch Flag | `-A x64` | `-A ARM64` |
| Lobster | Enabled | Disabled (`-DENABLE_LOBSTER=OFF`) |

**MSBuild Integration** [.github/workflows/build.yml:94-95]():
```yaml
- name: Add msbuild to PATH
  uses: microsoft/setup-msbuild@v3
```

**CMake Configuration** [.github/workflows/build.yml:96-104]():
- Uses generator `Visual Studio 18 2026` [.github/workflows/build.yml:99]().
- Uses static runtime linking for MSVC via `CMAKE_MSVC_RUNTIME_LIBRARY` [CMakeLists.txt:41]().

**Package Generation** [.github/workflows/build.yml:105-106]():
- Generates both NSIS installer (`.exe`) and ZIP archive (`.zip`).
- Includes platform-specific resource files like [platform/win/treesheets.rc:169-170]().

Sources: [.github/workflows/build.yml:72-129](), [CMakeLists.txt:41](), [CMakeLists.txt:169-170]()

---

### macOS Build Job (`build-mac`)

The macOS build [.github/workflows/build.yml:131-169]() produces a universal binary.

**macOS-Specific Configuration:**

1. **Minimum System Version** [.github/workflows/build.yml:135-147](): Environment variable `minmac: 10.15` is applied to `platform/osx/Info.plist`.
2. **Universal Binary** [.github/workflows/build.yml:148-149](): Configured via `-DCMAKE_OSX_ARCHITECTURES="arm64;x86_64"`.
3. **Bundle Configuration** [CMakeLists.txt:158-167]():
   - `MACOSX_BUNDLE=TRUE` creates the `.app` bundle.
   - Bundle identifier: `com.strlen.TreeSheets` [CMakeLists.txt:164]().
   - Icon file: `App.icns` [CMakeLists.txt:165]().

Sources: [.github/workflows/build.yml:131-169](), [CMakeLists.txt:158-167](), [platform/osx/Info.plist:1-64]()

---

## Caching Strategy

Build caching preserves `FetchContent` downloads (wxWidgets v3.3.3 and Lobster v2026.4) between runs.

| Platform | Cache Path | Cache Key Pattern |
|----------|-----------|-------------------|
| Linux | `_build/_deps` | `${{ runner.os }}-${{ matrix.arch }}-cmake-03-build-${{ hashFiles('CMakeLists.txt') }}` |
| Windows | `_build` | `${{ runner.os }}-${{ matrix.arch }}-cmake-03-build-${{ hashFiles('CMakeLists.txt') }}` |
| macOS | `_build/_deps` | `${{ runner.os }}-cmake-03-build-${{ hashFiles('CMakeLists.txt') }}` |

The cache key includes a hash of `CMakeLists.txt` to trigger a refresh if dependency URLs or versions (e.g., wxWidgets 3.3.3 [CMakeLists.txt:73]()) are updated.

Sources: [.github/workflows/build.yml:26-31](), [.github/workflows/build.yml:88-93](), [.github/workflows/build.yml:140-145](), [CMakeLists.txt:71-86]()

---

## Version Management

TreeSheets uses the GitHub Actions `run_number` as the version identifier for CI builds.

Title: Version Propagation from CI to Code Entities
```mermaid
graph LR
    subgraph "Version_Source"
        RunNumber["github.run_number<br/>(e.g., 1234)"]
    end
    
    subgraph "CMake_Configuration"
        CMakeVar["TREESHEETS_VERSION<br/>CMake variable"]
        ProjectVersion["PROJECT_VERSION<br/>CMakeLists.txt:17"]
    end
    
    subgraph "Binary_Artifacts"
        Executable["TreeSheets executable<br/>PACKAGE_VERSION define"]
        Packages["Package filenames<br/>TreeSheets-1234-*.deb/exe/dmg"]
    end
    
    subgraph "Release_Management"
        ReleaseTag["GitHub Release<br/>tag: 1234"]
    end
    
    RunNumber --> CMakeVar
    CMakeVar --> ProjectVersion
    ProjectVersion --> Executable
    ProjectVersion --> Packages
    RunNumber --> ReleaseTag
```

**Version Flow:**

1. **Workflow Level** [.github/workflows/build.yml:47](): Passes `run_number` to CMake.
2. **CMake Project** [CMakeLists.txt:5-17](): Sets `PROJECT_VERSION`. If `TREESHEETS_VERSION` is empty (local build), it generates a UTC timestamp [CMakeLists.txt:8]().
3. **Executable Compilation** [CMakeLists.txt:129](): Defines `PACKAGE_VERSION` preprocessor macro.

Sources: [.github/workflows/build.yml:47](), [CMakeLists.txt:5-17](), [CMakeLists.txt:129]()

---

## Artifact Management

The pipeline uses conditional logic to handle artifacts based on the triggering event.

### Release vs. Pull Request Flow

Title: Artifact Life-cycle and Distribution Logic
```mermaid
graph TB
    subgraph "Build_Completion"
        Packages["Generated Packages<br/>.deb, .exe, .zip, .dmg"]
    end
    
    subgraph "Event_Detection"
        EventCheck{"github.event_name"}
    end
    
    subgraph "Push_to_Master"
        CreateRelease["ncipollo/release-action@v1"]
        ReleaseConfig["allowUpdates: true<br/>tag: run_number"]
        GitHubRelease["GitHub Releases"]
    end
    
    subgraph "Pull_Request"
        UploadArtifact["actions/upload-artifact@v4"]
        PRArtifacts["PR Artifacts"]
    end
    
    Packages --> EventCheck
    EventCheck -->|"push"| CreateRelease
    CreateRelease --> ReleaseConfig
    ReleaseConfig --> GitHubRelease
    
    EventCheck -->|"pull_request"| UploadArtifact
    UploadArtifact --> PRArtifacts
```

**Permissions:** The workflow requires `contents: write` permission to create and update GitHub Releases and upload release artifacts [.github/workflows/build.yml:22-23]().

Sources: [.github/workflows/build.yml:54-70](), [.github/workflows/build.yml:107-128](), [.github/workflows/build.yml:152-168]()

---

# Page: Packaging

# Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/linux/com.strlen.TreeSheets.desktop
- platform/linux/com.strlen.TreeSheets.metainfo.xml.in
- platform/osx/App.icns
- platform/osx/Info.plist
- platform/win/treesheets.rc

</details>



## Purpose and Scope

This document explains how TreeSheets uses CPack to generate platform-specific installation packages. It covers the configuration of `.deb` packages for Debian-based Linux distributions, NSIS (Inno Setup) installers and ZIP archives for Windows, and `.dmg` disk images for macOS. The packaging system handles installation paths, file inclusion, architecture detection, and localization deployment.

For general build configuration and CMake options, see Build Configuration. For information about CI/CD automation that triggers packaging, see CI/CD Pipeline.

---

## CPack Overview

TreeSheets uses CMake's CPack module to automate the creation of platform-specific installers. CPack is configured at the end of `CMakeLists.txt` and triggered via the `package` target [CMakeLists.txt:309-344]().

The packaging configuration is conditionally applied based on the target platform, with different generators and settings for Linux, Windows, and macOS.

**Packaging Flow Diagram**

```mermaid
graph TB
    CMake["CMakeLists.txt<br/>Install Targets"]
    CPack["CPack Module<br/>include(CPack)"]
    
    subgraph Platform_Detection ["Platform Detection"]
        Platform{{"Platform?"}}
    end
    
    subgraph Linux_Configuration ["Linux Configuration"]
        DEB["CPACK_GENERATOR = DEB<br/>CPACK_DEBIAN_PACKAGE_*"]
        DEBOut["Output:<br/>treesheets_VERSION_ARCH.deb"]
    end
    
    subgraph Windows_Configuration ["Windows Configuration"]
        WIN["CPACK_GENERATOR = INNOSETUP, ZIP<br/>CPACK_INNOSETUP_*<br/>CPACK_PACKAGE_*"]
        WINOut["Output:<br/>TreeSheets-VERSION-winx64.exe<br/>TreeSheets-VERSION-winx64.zip"]
    end
    
    subgraph MacOS_Configuration ["macOS Configuration"]
        MAC["CPACK_GENERATOR = DragNDrop<br/>Bundle Properties"]
        MACOut["Output:<br/>TreeSheets-VERSION.dmg"]
    end
    
    CMake --> CPack
    CPack --> Platform
    
    Platform -->|"LINUX OR BSD"| DEB
    Platform -->|"WIN32"| WIN
    Platform -->|"APPLE"| MAC
    
    DEB --> DEBOut
    WIN --> WINOut
    MAC --> MACOut
```

Sources: [CMakeLists.txt:309-344]()

---

## Platform-Specific Packaging

### Linux: Debian Packages

Linux builds generate `.deb` packages using the DEB generator. Configuration is defined at [CMakeLists.txt:336-342]().

| CPack Variable | Value | Purpose |
|---|---|---|
| `CPACK_GENERATOR` | `"DEB"` | Use Debian package format |
| `CPACK_DEBIAN_PACKAGE_SECTION` | `"contrib/text"` | Package category in apt |
| `CPACK_DEBIAN_PACKAGE_MAINTAINER` | `"Wouter van Oortmerssen"` | Maintainer metadata |
| `CPACK_DEBIAN_PACKAGE_SHLIBDEPS` | `ON` | Auto-detect shared library dependencies |
| `CPACK_DEBIAN_FILE_NAME` | `DEB-DEFAULT` | Use default Debian naming convention |
| `CPACK_DEBIAN_PACKAGE_EPOCH` | `2` | Version epoch for upgrades |

The resulting package follows the naming pattern: `treesheets_<VERSION>_<ARCH>.deb`. The CI/CD workflow removes the epoch prefix from filenames at [.github/workflows/build.yml:50-53]().

**FHS-Compliant Installation Layout**

When `TREESHEETS_RELOCATABLE_INSTALLATION` is `OFF` (default), files are installed according to the Filesystem Hierarchy Standard using `GNUInstallDirs` [CMakeLists.txt:193-200]().

```mermaid
graph TD
    Root["/usr"]
    Bin["/usr/bin<br/>(TREESHEETS_BINDIR)"]
    Doc["/usr/share/doc/treesheets<br/>(TREESHEETS_DOCDIR)"]
    Data["/usr/share/treesheets<br/>(TREESHEETS_PKGDATADIR)"]
    Locale["/usr/share/locale<br/>(CMAKE_INSTALL_LOCALEDIR)"]
    Icons["/usr/share/icons/hicolor/scalable/apps"]
    Apps["/usr/share/applications"]
    
    Root --> Bin
    Root --> Doc
    Root --> Data
    Root --> Locale
    Root --> Icons
    Root --> Apps
    
    Bin --> TreeSheetsBin["TreeSheets executable"]
    Doc --> Docs["docs/<br/>readme*.html<br/>examples/"]
    Data --> Images["images/<br/>scripts/"]
    Icons --> SVG["com.strlen.TreeSheets.svg"]
    Apps --> Desktop["com.strlen.TreeSheets.desktop"]
```

Sources: [CMakeLists.txt:193-200](), [CMakeLists.txt:336-342](), [.github/workflows/build.yml:50-53]()

---

### Windows: Inno Setup Installer and ZIP Archive

Windows builds create two package types:

1. **Inno Setup Installer** (`.exe`) - GUI installer with wizard using the `INNOSETUP` generator [CMakeLists.txt:314-315]().
2. **ZIP Archive** - Portable installation [CMakeLists.txt:314-315]().

Configuration is defined at [CMakeLists.txt:314-335]().

| CPack Variable | Value | Purpose |
|---|---|---|
| `CPACK_GENERATOR` | `"INNOSETUP" "ZIP"` | Generate both installer and archive |
| `CPACK_PACKAGE_INSTALL_DIRECTORY` | `${CMAKE_PROJECT_NAME}` | Default install location |
| `CPACK_PACKAGE_EXECUTABLES` | `"TreeSheets" "TreeSheets"` | Start menu shortcuts |
| `CPACK_INNOSETUP_RUN_EXECUTABLES` | `"TreeSheets"` | Offer to run after install |
| `CPACK_INNOSETUP_LANGUAGES` | `"brazilianPortuguese" ...` | Installer UI languages |
| `CPACK_INNOSETUP_SETUP_PrivilegesRequired` | `"lowest"` | No admin rights needed |

**Architecture Detection**

The build system detects x64 vs ARM64 architecture and configures accordingly [CMakeLists.txt:318-325]().

```cmake
if(CMAKE_VS_PLATFORM_NAME STREQUAL "ARM64" OR CMAKE_SYSTEM_PROCESSOR MATCHES "ARM64|arm64")
    set(CPACK_INNOSETUP_SETUP_ArchitecturesAllowed "arm64")
    set(ARCH_NAME "winarm64")
else()
    set(CPACK_INNOSETUP_SETUP_ArchitecturesAllowed "x64compatible")
    set(ARCH_NAME "winx64")
endif()
set(CPACK_PACKAGE_FILE_NAME "${CMAKE_PROJECT_NAME}-${PROJECT_VERSION}-${ARCH_NAME}")
```

**Windows Installation Layout (Relative Paths)**

```mermaid
graph TD
    Root["Installation Root<br/>(e.g., C:\Program Files\TreeSheets)"]
    
    Root --> Exe["TreeSheets.exe"]
    Root --> Translations["translations/"]
    Root --> Docs["docs/"]
    Root --> Examples["examples/"]
    Root --> Images["images/"]
    Root --> Scripts["scripts/"]
    Root --> Readme["readme*.html"]
    
    Translations --> DE["de/ts.mo"]
    Translations --> FR["fr_FR/ts.mo"]
```

Sources: [CMakeLists.txt:314-335](), [CMakeLists.txt:318-325]()

---

### macOS: Disk Image

macOS builds create `.dmg` disk images containing a drag-and-drop application bundle using the `DragNDrop` generator [CMakeLists.txt:312-313]().

**Application Bundle Structure**

The macOS bundle is configured at [CMakeLists.txt:158-167]():

```cmake
set_target_properties(TreeSheets PROPERTIES
    MACOSX_BUNDLE TRUE
    MACOSX_BUNDLE_BUNDLE_NAME "${CMAKE_PROJECT_NAME}"
    MACOSX_BUNDLE_BUNDLE_VERSION "${CMAKE_PROJECT_VERSION}"
    MACOSX_BUNDLE_COPYRIGHT "Copyright © 2025 Wouter van Oortmerssen and Tobias Predel. All rights reserved."
    MACOSX_BUNDLE_GUI_IDENTIFIER "com.strlen.TreeSheets"
    MACOSX_BUNDLE_ICON_FILE "App.icns"
    MACOSX_BUNDLE_INFO_PLIST "${CMAKE_SOURCE_DIR}/platform/osx/Info.plist"
)
```

The `Info.plist` template at [platform/osx/Info.plist:1-64]() defines bundle metadata including document type associations for `.cts` files [platform/osx/Info.plist:7-21](), supported localizations [platform/osx/Info.plist:30-39](), and high-resolution display support [platform/osx/Info.plist:54-55]().

Sources: [CMakeLists.txt:312-313](), [CMakeLists.txt:158-167](), [platform/osx/Info.plist:1-64]()

---

## File Installation Rules

The installation rules specify which files are included in packages and where they are installed.

### Core Files

The build system installs the executable and associated data directories [CMakeLists.txt:255-261]().

```mermaid
graph LR
    subgraph Source_Files ["Source Files"]
        TSTarget["TreeSheets executable"]
        TSDocs["TS/docs/"]
        TSReadme["TS/readme*.html"]
        TSExamples["TS/examples/"]
        TSImages["TS/images/"]
        TSScripts["TS/scripts/"]
    end
    
    subgraph Installation_Paths ["Installation Paths"]
        BinDir["${TREESHEETS_BINDIR}"]
        DocDir["${TREESHEETS_DOCDIR}"]
        DataDir["${TREESHEETS_PKGDATADIR}"]
    end
    
    TSTarget --> BinDir
    TSDocs --> DocDir
    TSReadme --> DocDir
    TSExamples --> DocDir
    TSImages --> DataDir
    TSScripts --> DataDir
```

Sources: [CMakeLists.txt:255-261]()

---

### Lobster Scripting Modules

When `ENABLE_LOBSTER` is `ON`, core Lobster modules are installed to the script modules directory [CMakeLists.txt:262-270]().

```cmake
if(ENABLE_LOBSTER)
    set(lobster_modules
        ${lobster_SOURCE_DIR}/modules/std.lobster
        ${lobster_SOURCE_DIR}/modules/stdtype.lobster
        ${lobster_SOURCE_DIR}/modules/vec.lobster
        ${lobster_SOURCE_DIR}/modules/color.lobster
    )
    install(FILES ${lobster_modules} DESTINATION ${TREESHEETS_PKGDATADIR}/scripts/modules)
endif(ENABLE_LOBSTER)
```

Sources: [CMakeLists.txt:262-270]()

---

### Localization Files

Translation files are installed to platform-specific paths [CMakeLists.txt:272-307]().

| Platform | Path Pattern |
|---|---|
| Windows | `translations/${locale}/ts.mo` |
| macOS | `TreeSheets.app/Contents/Resources/translations/${locale}.lproj/ts.mo` |
| Linux (FHS) | `${CMAKE_INSTALL_FULL_LOCALEDIR}/${locale}/LC_MESSAGES/ts.mo` |

Sources: [CMakeLists.txt:272-307]()

---

## Packaging in CI/CD

The GitHub Actions workflow triggers packaging for all platforms [.github/workflows/build.yml:1-169]().

### CI Packaging Targets

| Job | Build Target | Output Artifacts |
|---|---|---|
| `build-linux` | `package` | `treesheets_*.deb` [.github/workflows/build.yml:49-62]() |
| `build-windows` | `package` | `TreeSheets-*.exe`, `TreeSheets-*.zip` [.github/workflows/build.yml:105-115]() |
| `build-mac` | `package` | `TreeSheets-*.dmg` [.github/workflows/build.yml:150-160]() |

The macOS build creates a universal binary supporting both architectures [.github/workflows/build.yml:149]():
```bash
-DCMAKE_OSX_ARCHITECTURES="arm64;x86_64"
```

For Windows ARM64 builds, Lobster is disabled due to tinycc limitations [.github/workflows/build.yml:83]():
```yaml
extra_flags: "-A ARM64 -DENABLE_LOBSTER=OFF"
```

Sources: [.github/workflows/build.yml:49-62](), [.github/workflows/build.yml:105-115](), [.github/workflows/build.yml:150-160](), [.github/workflows/build.yml:83](), [.github/workflows/build.yml:149]()

---

# Page: Cross-Platform Considerations

# Cross-Platform Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- platform/linux/toolchain-mingw64.cmake
- platform/osx/Info.plist

</details>



## Purpose and Scope

This document explains how TreeSheets achieves cross-platform compatibility across Windows, macOS, and Linux. It covers platform detection mechanisms, conditional compilation directives, platform-specific build configurations, installation path handling, and platform abstractions. TreeSheets leverages the **wxWidgets** framework to provide a native look and feel while maintaining a single codebase.

## Supported Platforms and Architectures

TreeSheets supports three major desktop operating systems with multiple CPU architectures:

| Platform | Architectures | Build Runner | Package Format |
|----------|--------------|--------------|----------------|
| Windows | x64, ARM64 | `windows-latest`, `windows-11-vs2026-arm` | `.exe` (NSIS), `.zip` |
| macOS | Universal Binary (x64 + ARM64) | `macos-latest` | `.dmg` |
| Linux | x64, ARM64 | `ubuntu-latest`, `ubuntu-24.04-arm` | `.deb` |

The macOS build uses `CMAKE_OSX_ARCHITECTURES="arm64;x86_64"` to produce a single Universal Binary that runs natively on both Intel and Apple Silicon Macs [[.github/workflows/build.yml:149]](). Windows ARM64 builds currently disable Lobster scripting (`-DENABLE_LOBSTER=OFF`) because `tinycc` (used by Lobster) does not fully support Windows on ARM [[.github/workflows/build.yml:83]](). The Windows ARM64 build utilizes the `windows-11-vs2026-arm` runner with Visual Studio 2026 [[.github/workflows/build.yml:82-99]]().

**Sources:** [[.github/workflows/build.yml:13-21]](), [[.github/workflows/build.yml:73-83]](), [[.github/workflows/build.yml:131-150]](), [[CMakeLists.txt:158-175]]()

## Platform Detection and Conditional Compilation

### Code Entity Mapping
The following diagram bridges natural language platform concepts to specific code entities used for detection and implementation.

```mermaid
graph TB
    subgraph "Platform Detection Logic"
        WIN_MACRO["WIN32 / _WIN32 / MSVC"]
        MAC_MACRO["APPLE"]
        LINUX_MACRO["LINUX / BSD"]
        MSVC_MACRO["MSVC"]
    end
    
    subgraph "Code Implementation Entities"
        WinImpl["platform/win/treesheets.rc"]
        MacImpl["MACOSX_BUNDLE / platform/osx/Info.plist"]
        LinuxImpl["TREESHEETS_RELOCATABLE_INSTALLATION"]
        MSVCImpl["CMAKE_MSVC_RUNTIME_LIBRARY"]
    end
    
    WIN_MACRO --> WinImpl
    MAC_MACRO --> MacImpl
    LINUX_MACRO --> LinuxImpl
    MSVC_MACRO --> MSVCImpl
```

TreeSheets uses preprocessor macros and CMake logic to handle platform-specific implementation details:

### Windows Specifics
- **Resource Compilation**: Attaching `platform/win/treesheets.rc` for icons and metadata on Windows builds [[CMakeLists.txt:169-170]]().
- **Linker Requirements**: Windows builds link against `imm32` for Input Method Editor (IME) support [[CMakeLists.txt:174]]().
- **Compiler Configuration**: MSVC builds are configured to use static runtime libraries (`MultiThreaded` or `MultiThreadedDebug`) to ensure the binary is portable without requiring external VC++ redistributables [[CMakeLists.txt:40-44]]().
- **Crash Reporting**: On Windows, the Lobster library includes `StackWalker.cpp` and `StackWalkerHelpers.cpp` for detailed crash diagnostics [[CMakeLists.txt:105-109]]().

### macOS Specifics
- **Bundle Configuration**: The application is configured as a `MACOSX_BUNDLE` with metadata including the identifier `com.strlen.TreeSheets` and icon `App.icns` [[CMakeLists.txt:159-166]]().
- **Info.plist**: A custom `Info.plist` template is used to define document types (`.cts`), high-resolution capability, and localizations [[platform/osx/Info.plist:7-61]]().
- **Minimum Version**: The CI pipeline enforces a minimum system version (e.g., macOS 10.15) using `PlistBuddy` to modify the plist before compilation [[.github/workflows/build.yml:147]]().

### Linux and BSD Specifics
- **Installation Hierarchy**: Linux builds provide an option `TREESHEETS_RELOCATABLE_INSTALLATION`. If OFF, the build uses `GNUInstallDirs` to define absolute paths for `LOCALEDIR`, `TREESHEETS_DOCDIR`, and `TREESHEETS_PKGDATADIR` [[CMakeLists.txt:190-200]]().
- **Compiler Flags**: GCC-specific flags are used to silence warnings with high false-positive rates, such as `-Wno-array-bounds` and `-Wno-maybe-uninitialized` [[CMakeLists.txt:47-50]]().

**Sources:** [[CMakeLists.txt:40-50]](), [[CMakeLists.txt:105-109]](), [[CMakeLists.txt:158-175]](), [[CMakeLists.txt:189-201]](), [[platform/osx/Info.plist:1-63]](), [[.github/workflows/build.yml:147]]()

## Installation Paths and Resource Location

### Path Definition Flow
The following diagram illustrates how the build system defines resource paths for non-relocatable Linux installations.

```mermaid
graph TD
    subgraph "CMake Path Definition"
        GNU["include(GNUInstallDirs)"]
        PKGDATADIR["TREESHEETS_PKGDATADIR = CMAKE_INSTALL_DATADIR/TreeSheets"]
        DOCDIR["TREESHEETS_DOCDIR = CMAKE_INSTALL_DOCDIR"]
        LOCALEDIR["LOCALEDIR = CMAKE_INSTALL_FULL_LOCALEDIR"]
    end
    
    subgraph "C++ Compilation"
        DEF["target_compile_definitions(TreeSheets PRIVATE ...)"]
    end
    
    GNU --> PKGDATADIR
    GNU --> DOCDIR
    PKGDATADIR --> DEF
    DOCDIR --> DEF
    LOCALEDIR --> DEF
```

On Linux systems following the Filesystem Hierarchy Standard (FHS), paths are baked into the binary at compile time using `target_compile_definitions` in `CMakeLists.txt`. This allows the application to find its resources (translations, help files) regardless of the current working directory.

**Sources:** [[CMakeLists.txt:189-201]]()

## Build System and Packaging

### CMake Configuration
TreeSheets uses CMake 3.25+ to abstract compiler differences:
- **Interprocedural Optimization (IPO)**: Enabled via `check_ipo_supported` to improve performance across platforms [[CMakeLists.txt:23-33]]().
- **Static Linking**: The project favors static linking for dependencies like `wxWidgets` (v3.3.3) and `lobster` (v2026.4) to simplify distribution [[CMakeLists.txt:71-86]](), [[CMakeLists.txt:92]]().
- **Sanitizers**: AddressSanitizer (ASAN) support is togglable via `ENABLE_ASAN`, using `/fsanitize=address` for MSVC and `-fsanitize=address -fno-omit-frame-pointer` for other compilers [[CMakeLists.txt:149-156]]().

### CI/CD and Package Generation
The GitHub Actions workflow (`.github/workflows/build.yml`) automates the creation of platform-specific packages using CPack:
- **Windows**: Generates an `EXE` (Nullsoft Installer) and a `ZIP` archive [[.github/workflows/build.yml:115]]().
- **macOS**: Generates a `DMG` disk image [[.github/workflows/build.yml:160]]().
- **Linux**: Generates a binary `DEB` package [[.github/workflows/build.yml:62]]().

### Cross-Compilation
The repository includes a toolchain file `platform/linux/toolchain-mingw64.cmake` for cross-compiling from Linux to Windows using MinGW. This configuration forces static linking of GCC runtime libraries and disables Lobster scripting and IPO to ensure a smooth MinGW build [[platform/linux/toolchain-mingw64.cmake:1-27]]().

**Sources:** [[CMakeLists.txt:23-33]](), [[CMakeLists.txt:71-86]](), [[CMakeLists.txt:149-156]](), [[.github/workflows/build.yml:48-70]](), [[.github/workflows/build.yml:105-128]](), [[.github/workflows/build.yml:150-169]](), [[platform/linux/toolchain-mingw64.cmake:1-27]]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/tutorial-pt_BR.cts
- TS/translations/de/ts.mo
- TS/translations/de/ts.po
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot

</details>



This document describes TreeSheets' internationalization (i18n) system, which enables the user interface to be displayed in multiple languages. The system follows standard GNU gettext conventions for string extraction, translation, and runtime loading.

For information about the build system that compiles translations, see [Build Configuration](#5.1). For runtime application initialization, see [Application Lifecycle](#2.1).

---

## Overview

TreeSheets uses **GNU gettext** for internationalization, providing a proven workflow for managing translations. The system extracts translatable strings from C++ source code into a master template file (`ts.pot`), which translators use to create language-specific translations (`.po` files). These are compiled into binary message catalogs (`.mo` files) that the application loads at runtime based on user language preferences.

The i18n infrastructure supports over 10 languages and allows community members to contribute translations without modifying source code. All UI strings visible to users are wrapped in gettext macros, making them available for translation.

For details on the technical implementation, see [Translation System](#6.1).

**Sources:** [TS/translations/ts.pot:1-20](), [TS/translations/readme_translations.txt:7-9]()

---

## Architecture Overview

The following diagram illustrates the relationship between source code macros, the Gettext toolchain, and the runtime loading mechanism.

### Translation Data Flow
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        POT["ts.pot (Master Template)"]
        PO_DE["de/ts.po (German)"]
        PO_PT["pt_BR/ts.po (Portuguese)"]
    end
    
    subgraph "Code_Entity_Space"
        MACRO["_() Macro / wxGetTranslation"]
        WXLOC["wxLocale Class"]
        SYS["System Class"]
        MO["ts.mo (Binary Catalog)"]
    end
    
    MACRO -- "xgettext (genpot.bat)" --> POT
    POT -- "msginit/msgmerge" --> PO_DE
    POT -- "msginit/msgmerge" --> PO_PT
    
    PO_DE -- "msgfmt (compile.bat)" --> MO
    PO_PT -- "msgfmt (compile.bat)" --> MO
    
    MO -- "AddCatalog()" --> WXLOC
    SYS -- "Initializes" --> WXLOC
    WXLOC -- "Lookup" --> MACRO
```

**Sources:** [TS/translations/ts.pot:1-32](), [TS/translations/de/ts.po:1-16](), [TS/translations/pt_BR/ts.po:1-21](), [TS/translations/readme_translations.txt:10-24]()

---

## File Structure

The translation system organizes files in a hierarchical structure under `TS/translations/`. Each language has its own directory containing the source translation (`.po`) and the compiled binary (`.mo`).

### I18n Directory Hierarchy
```mermaid
graph TD
    ROOT["TS/translations/"]
    
    POT["ts.pot (Master Template)"]
    README["readme_translations.txt"]
    
    subgraph "Language_Directories"
        DE["de/"]
        PT["pt_BR/"]
    end
    
    PO["ts.po (Source)"]
    MO["ts.mo (Compiled)"]
    BATCH["merge.bat / compile.bat"]
    
    ROOT --> POT
    ROOT --> README
    ROOT --> DE
    ROOT --> PT
    
    DE --> PO
    DE --> MO
    DE --> BATCH
    PT --> PO
    PT --> MO
    PT --> BATCH
```

| Path | Purpose |
|------|---------|
| `ts.pot` | Master template file containing all extractable strings from source code [TS/translations/ts.pot:1-11]() |
| `readme_translations.txt` | Documentation for the translation workflow and tools [TS/translations/readme_translations.txt:1-25]() |
| `{lang}/ts.po` | Human-editable translation file for a specific language [TS/translations/de/ts.po:1-16]() |
| `{lang}/ts.mo` | Compiled binary message catalog loaded at runtime [TS/translations/de/ts.mo:1]() |

**Sources:** [TS/translations/ts.pot:1-11](), [TS/translations/de/ts.po:1-16](), [TS/translations/pt_BR/ts.po:1-21](), [TS/translations/readme_translations.txt:1-25]()

---

## Supported Languages

TreeSheets currently supports a wide range of languages including German, French, Italian, Brazilian Portuguese, Russian, Korean, Chinese, and Vietnamese. For a full list including maintainers and completion status, see [Supported Languages](#6.2).

| Language | Locale Code | PO File Path |
|----------|-------------|--------------|
| German | `de` | `TS/translations/de/ts.po` [TS/translations/de/ts.po:13]() |
| Portuguese (Brazil) | `pt_BR` | `TS/translations/pt_BR/ts.po` [TS/translations/pt_BR/ts.po:16]() |

**Sources:** [TS/translations/de/ts.po:1-18](), [TS/translations/pt_BR/ts.po:1-22]()

---

## Translation Workflow

The process of updating translations involves extracting new strings from the C++ source, merging them into existing `.po` files, and recompiling the binary catalogs. For a step-by-step guide, see [Translation Workflow](#6.3).

**Workflow Summary:**
1. **Extraction**: Strings are extracted from source to update `ts.pot` using `genpot.bat` [TS/translations/ts.pot:11](), [TS/translations/readme_translations.txt:10-11]().
2. **Initialization**: New languages are initialized via `msginit` [TS/translations/readme_translations.txt:13-17]().
3. **Merging**: New strings are merged into existing language-specific `.po` files using `msgmerge` via `merge.bat` [TS/translations/readme_translations.txt:19-21]().
4. **Translation**: Use a tool like **Poedit** to fill in `msgstr` entries [TS/translations/pt_BR/ts.po:21]().
5. **Compilation**: Generate the `ts.mo` binary file from the `.po` source using `msgfmt` via `compile.bat` [TS/translations/de/ts.mo:1](), [TS/translations/readme_translations.txt:23-24]().

**Sources:** [TS/translations/ts.pot:11](), [TS/translations/pt_BR/ts.po:21](), [TS/translations/de/ts.mo:1](), [TS/translations/readme_translations.txt:10-24]()

---

## Runtime Loading

The application initializes the translation system during the startup phase. The `System` class coordinates with `wxLocale` to load the appropriate catalog based on user settings.

**Key UI Strings for Language Selection:**
- `msgid "Change language..."` [TS/translations/ts.pot:363]()
- `msgid "Available languages"` [TS/translations/ts.pot:284]()
- `msgid "Change interface language"` [TS/translations/ts.pot:359]()

If a translation for a specific string is missing in the `.mo` file, the system defaults to the original English `msgid`.

**Sources:** [TS/translations/ts.pot:363](), [TS/translations/ts.pot:284](), [TS/translations/ts.pot:359]()

---

## Tutorial Translations

In addition to UI strings, TreeSheets provides translated tutorial files. These are native `.cts` files that provide an interactive introduction to the software in the user's language.

**Example:**
- `TS/examples/tutorial-pt_BR.cts` [TS/examples/tutorial-pt_BR.cts:1]()

These files allow users to learn the hierarchical grid system using content already localized to their native tongue. Documentation for these tutorials is also available in HTML format, such as `tutorial-pt_BR.html`.

**Sources:** [TS/examples/tutorial-pt_BR.cts:1-14](), [TS/docs/tutorial-pt_BR.html:1-5]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/tutorial-pt_BR.cts
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.mo
- TS/translations/ts.po
- TS/translations/ts.pot

</details>



TreeSheets implements internationalization using the GNU Gettext framework. The system extracts translatable strings from C++ source files marked with the `_()` macro, stores them in `.po` (Portable Object) files for human translation, and compiles them into binary `.mo` (Machine Object) files for runtime lookup.

The translation workflow involves four Gettext tools: `xgettext` (extraction), `msginit` (initialization), `msgmerge` (synchronization), and `msgfmt` (compilation) [TS/translations/readme_translations.txt:3-5](). The system supports 10+ languages including German, Brazilian Portuguese, Russian, French, Italian, Chinese, Vietnamese, and Korean.

---

## Gettext Workflow Pipeline

The following diagram illustrates the data flow from source code to the runtime translation lookup.

**Natural Language to Code Entity Mapping**
| System Concept | Code Entity / File Path |
|:---|:---|
| String Extraction | `xgettext` command in [src/genpot.bat:1]() |
| Master Template | [TS/translations/ts.pot:1-21]() |
| Translation Macro | `_()` keyword targeted by `xgettext` in [src/genpot.bat:1]() |
| Translation Sync | `msgmerge` tool referenced in [TS/translations/readme_translations.txt:19-21]() |
| Binary Catalog | `ts.mo` compiled via `msgfmt` in [TS/translations/readme_translations.txt:23-24]() |

**Translation Pipeline Diagram**
```mermaid
graph TB
    subgraph "SourceFiles"
        src_tsframe["tsframe.h"]
        src_document["document.h"]
        src_system["system.h"]
        src_wxtools["wxtools.h"]
    end
    
    subgraph "Extraction_xgettext"
        genpot["src/genpot.bat"]
        xgettext_cmd["xgettext --keyword=_ --sort-output --no-location"]
    end
    
    subgraph "MasterTemplate"
        ts_pot["TS/translations/ts.pot"]
    end
    
    subgraph "Initialization_msginit"
        msginit_cmd["msginit --input ts.pot --locale=lang --output=lang/ts.po"]
    end
    
    subgraph "TranslationFiles_PO"
        pt_po["TS/translations/pt_BR/ts.po"]
        vi_po["TS/translations/ts.po (Vietnamese)"]
        de_po["TS/translations/de/ts.po"]
    end
    
    subgraph "Update_msgmerge"
        merge_cmd["msgmerge via lang/merge.bat"]
    end
    
    subgraph "Compilation_msgfmt"
        compile_cmd["msgfmt via lang/compile.bat"]
    end
    
    subgraph "BinaryCatalogs_MO"
        pt_mo["TS/translations/pt_BR/ts.mo"]
        vi_mo["TS/translations/ts.mo (Vietnamese)"]
        de_mo["TS/translations/de/ts.mo"]
    end
    
    subgraph "Runtime"
        wxlocale["wxLocale Loading"]
        gettext_lookup["gettext() / _() macro"]
    end
    
    src_tsframe --> genpot
    src_document --> genpot
    src_system --> genpot
    src_wxtools --> genpot
    
    genpot --> xgettext_cmd
    xgettext_cmd --> ts_pot
    
    ts_pot --> msginit_cmd
    msginit_cmd --> pt_po
    msginit_cmd --> vi_po
    
    ts_pot --> merge_cmd
    merge_cmd --> pt_po
    
    pt_po --> compile_cmd
    vi_po --> compile_cmd
    de_po --> compile_cmd
    
    compile_cmd --> pt_mo
    compile_cmd --> vi_mo
    compile_cmd --> de_mo
    
    pt_mo --> wxlocale
    vi_mo --> wxlocale
    
    wxlocale --> gettext_lookup
```

**Workflow Steps:**

1.  **Extraction**: `xgettext` scans C++ source files for `_("string")` calls and generates `TS/translations/ts.pot` [src/genpot.bat:1]().
2.  **Initialization**: `msginit` creates language-specific `.po` files from the `.pot` template for new languages [TS/translations/readme_translations.txt:13-17]().
3.  **Translation**: Human translators edit `.po` files, mapping `msgid` (English) to `msgstr` (target language) [TS/translations/pt_BR/ts.po:24-25]().
4.  **Synchronization**: `msgmerge` updates existing `.po` files when the source template changes, preserving existing translations [TS/translations/readme_translations.txt:19-21]().
5.  **Compilation**: `msgfmt` compiles human-readable `.po` files into binary `.mo` catalogs for deployment [TS/translations/readme_translations.txt:23-24]().

**Sources:**
- [src/genpot.bat:1]()
- [TS/translations/readme_translations.txt:1-25]()
- [TS/translations/ts.pot:1-21]()

---

## Directory Structure and File Organization

TreeSheets maintains translations in the `TS/translations/` directory, organized by locale codes.

```
TS/translations/
├── ts.pot                           # Master template (extracted from src/)
├── ts.po                            # Vietnamese translation file
├── ts.mo                            # Vietnamese binary catalog
├── readme_translations.txt          # Workflow documentation
├── pt_BR/
│   ├── ts.po                       # Brazilian Portuguese translations
│   └── ts.mo                       # Binary catalog
├── de/
│   ├── ts.po                       # German translations
│   └── ts.mo                       # Binary catalog
```

### Locale Naming Convention

TreeSheets follows ISO 639 (language) and ISO 3166 (country) standards [TS/translations/readme_translations.txt:13-17]():

| Format | Example | Usage |
| :--- | :--- | :--- |
| 2-letter | `de`, `it`, `fr` | Single primary language variant |
| 5-letter | `pt_BR`, `vi_VN` | Language + regional variant |

The underscore separator (`_`) is the standard for regional locale identifiers [TS/translations/readme_translations.txt:16-17]().

**Sources:**
- [TS/translations/readme_translations.txt:13-17]()
- [TS/translations/pt_BR/ts.po:1-21]()
- [TS/translations/ts.po:1-12]()

---

## File Format Specifications

### .pot Format (Portable Object Template)

The master template [TS/translations/ts.pot:1-21]() contains all extractable strings. It acts as the source of truth for all translation efforts.

```po
# SOME DESCRIPTIVE TITLE.
#, fuzzy
msgid ""
msgstr ""
"Project-Id-Version: PACKAGE VERSION\n"
"POT-Creation-Date: 2026-06-27 12:14+0200\n"

#, c-format
msgid "%d cell(s)"
msgstr ""

msgid "&About..."
msgstr ""
```

**Entry Structure:**
- `msgid`: The original English string used as the key in source code [TS/translations/ts.pot:21]().
- `msgstr`: Empty in the template; holds the translation in `.po` files [TS/translations/ts.pot:22]().
- `#, c-format`: A flag indicating the string contains variables like `%d` or `%s` [TS/translations/ts.pot:20]().

**Sources:**
- [TS/translations/ts.pot:1-32]()

### .po Format (Portable Object)

Language-specific translation files map `msgid` to `msgstr` [TS/translations/pt_BR/ts.po:24-25]().

```po
msgid ""
msgstr ""
"Project-Id-Version: treesheets 3349106752\n"
"Language: pt_BR\n"
"Content-Type: text/plain; charset=UTF-8\n"
"Content-Transfer-Encoding: 8bit\n"

#, c-format
msgid "%d cell(s)"
msgstr "%d célula(s)"
```

**Metadata Fields:**
- `Language`: Specifies the target locale [TS/translations/pt_BR/ts.po:16]().
- `Content-Type`: TreeSheets uses `UTF-8` encoding for all translation files to support diverse character sets [TS/translations/pt_BR/ts.po:18]().

**Sources:**
- [TS/translations/pt_BR/ts.po:1-39]()
- [TS/translations/ts.po:1-25]()

### .mo Format (Machine Object)

Binary catalogs like [TS/translations/pt_BR/ts.mo:1-21]() are compiled versions of `.po` files. They are optimized for fast runtime lookup by the `wxLocale` system.

**Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ui_str["'1:1 scale restored.'"]
    end
    
    subgraph "CodeEntitySpace"
        macro["_() Macro"]
        wxGetTrans["wxGetTranslation()"]
        mo_file["ts.mo Binary"]
        hash_tbl["MO Hash Table"]
    end
    
    ui_str --> macro
    macro --> wxGetTrans
    wxGetTrans --> mo_file
    mo_file --> hash_tbl
    hash_tbl --> translated_str["'Escala 1:1 restaurada.'"]
```

**Sources:**
- [TS/translations/pt_BR/ts.mo:1-21]()
- [TS/translations/pt_BR/ts.po:235-236]()

---

## Toolchain and Workflow Details

### xgettext: String Extraction

The extraction process scans source files for the `_()` keyword. The configuration in `genpot.bat` targets strings across the application source [src/genpot.bat:1]().

| Parameter | Purpose | Source |
| :--- | :--- | :--- |
| `--keyword=_` | Defines the extraction macro | [src/genpot.bat:1]() |
| `--sort-output` | Ensures consistent file ordering for diffing | [src/genpot.bat:1]() |
| `--no-location` | Prevents line number noise in template updates | [src/genpot.bat:1]() |

### msgmerge: Synchronization

When the source code is updated and `ts.pot` is regenerated, existing translations are synchronized using `msgmerge`. This process is typically encapsulated in a `merge.bat` script within each language directory to merge new strings into the existing `ts.po` while preserving existing work [TS/translations/readme_translations.txt:19-21]().

### msgfmt: Compilation

Translators must compile their `.po` files into `.mo` files for the application to use them at runtime. This is done via `msgfmt`, often triggered by a `compile.bat` script located in the specific language subdirectory [TS/translations/readme_translations.txt:23-24]().

---

## Localized Tutorial Content

In addition to UI strings, TreeSheets supports localized tutorial content. These are native `.cts` files containing translated instructions and examples:
- [TS/examples/tutorial-pt_BR.cts:1-14]()

These files allow users to learn the application in their native language using the actual TreeSheets interface. The file format is binary (starting with the `TSFF` header) and includes compressed data and embedded images [TS/examples/tutorial-pt_BR.cts:1-3](). There is also corresponding HTML documentation for tutorials in different languages, such as Brazilian Portuguese [TS/docs/tutorial-pt_BR.html:1-52]().

**Sources:**
- [TS/translations/readme_translations.txt:1-25]()
- [TS/examples/tutorial-pt_BR.cts:1-25]()
- [TS/docs/tutorial-pt_BR.html:1-52]()

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/examples/contrib/intro-ko.cts
- TS/examples/tutorial-ru.cts
- TS/examples/tutorial-zh_TW.cts
- TS/examples/unicode_test-ko.cts
- TS/examples/unicode_test.cts
- TS/translations/de/ts.mo
- TS/translations/de/ts.po
- TS/translations/fr_FR/ts.mo
- TS/translations/fr_FR/ts.po
- TS/translations/it/ts.mo
- TS/translations/it/ts.po
- TS/translations/ko/ts.mo
- TS/translations/ko/ts.po
- TS/translations/ru_RU/compile.sh
- TS/translations/ru_RU/help_localization.md
- TS/translations/ru_RU/info_Focus&Approaches.md
- TS/translations/ru_RU/merge.sh
- TS/translations/ru_RU/ts.mo
- TS/translations/ru_RU/ts.po
- TS/translations/vi/ts.mo
- TS/translations/vi/ts.po
- TS/translations/zh_CN/ts.mo
- TS/translations/zh_CN/ts.po
- TS/translations/zh_TW/compile.bat
- TS/translations/zh_TW/merge.bat
- TS/translations/zh_TW/ts.mo
- TS/translations/zh_TW/ts.po
- src/genpot.bat
- src/pot_update.sh

</details>



This document lists all languages currently supported by TreeSheets and provides information about their translation status, maintainers, and file organization. For technical details about the translation system implementation, see Translation System. For information about adding new translations or updating existing ones, see Translation Workflow.

## Overview

TreeSheets supports multiple languages through a gettext-based internationalization system. Each supported language has corresponding `.po` (Portable Object) source files containing human-readable translations and `.mo` (Machine Object) compiled binary files for runtime use by the application.

## Currently Supported Languages

TreeSheets provides translation support for several major languages. Each translation consists of a `.po` source file and a compiled `.mo` binary catalog:

| Language | Locale Code | .po File | .mo File | Last Updated | Translator/Maintainer |
|----------|-------------|----------|----------|--------------|----------------------|
| German | `de` | `TS/translations/de/ts.po` | `TS/translations/de/ts.mo` | 2022-11-14 | Tobias Predel |
| Russian | `ru_RU` | `TS/translations/ru_RU/ts.po` | `TS/translations/ru_RU/ts.mo` | 2026-04-20 | Александр Устинов (Alexander Ustinov) |
| Korean | `ko` | `TS/translations/ko/ts.po` | `TS/translations/ko/ts.mo` | 2026-06-28 | VenusGirl |
| French | `fr_FR` | `TS/translations/fr_FR/ts.po` | `TS/translations/fr_FR/ts.mo` | 2023-11-11 | Tobias Predel |
| Italian | `it` | `TS/translations/it/ts.po` | `TS/translations/it/ts.mo` | 2026-02-19 | Albano Battistella |
| Chinese (Simplified) | `zh_CN` | `TS/translations/zh_CN/ts.po` | `TS/translations/zh_CN/ts.mo` | 2025-08-24 | xbeta |
| Chinese (Traditional)| `zh_TW` | `TS/translations/zh_TW/ts.po`| `TS/translations/zh_TW/ts.mo`| (Not specified)| (Not specified) |
| Vietnamese | `vi` | `TS/translations/vi/ts.po` | `TS/translations/vi/ts.mo` | 2024-05-15 | (Not specified) |
| Brazilian Portuguese | `pt_BR` | `TS/translations/pt_BR/ts.po` | `TS/translations/pt_BR/ts.mo` | 2026-05-08 | Georger Araújo |

Sources: [TS/translations/de/ts.po:11-13](), [TS/translations/ru_RU/ts.po:12-15](), [TS/translations/ko/ts.po:12-15](), [TS/translations/fr_FR/ts.po:11-14](), [TS/translations/it/ts.po:10-14](), [TS/translations/zh_CN/ts.po:12-15](), [TS/translations/vi/ts.po:1-10](), [TS/translations/zh_TW/ts.po:1-10]()

## Translation File Organization

### Directory Structure

Each language translation resides in its own subdirectory under `TS/translations/`. The directory name matches the locale code used by the system.

```
TS/translations/
├── de/                       # German
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
├── ru_RU/                    # Russian
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
├── ko/                       # Korean
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
├── fr_FR/                    # French
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
├── it/                       # Italian
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
├── zh_CN/                    # Chinese Simplified
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
├── zh_TW/                    # Chinese Traditional
│   ├── ts.po                 # Source
│   └── ts.mo                 # Binary
└── vi/                       # Vietnamese
    ├── ts.po                 # Source
    └── ts.mo                 # Binary
```

Sources: [TS/translations/de/ts.po:1-18](), [TS/translations/ru_RU/ts.po:1-20](), [TS/translations/ko/ts.po:1-20](), [TS/translations/fr_FR/ts.po:1-18](), [TS/translations/it/ts.po:1-18](), [TS/translations/zh_CN/ts.po:1-20](), [TS/translations/vi/ts.po:1-10](), [TS/translations/zh_TW/ts.po:1-10]()

### Data Flow and Translation Lifecycle

The following diagram illustrates how natural language strings move from the source code into the localized UI for the supported languages.

Title: Internationalization Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserStrings["msgid 'Add Cell Text as Tag'"]
        DE_Trans["msgstr 'Zellentext als Schlagwort hinzufügen'"]
        RU_Trans["msgstr 'Добавить Текст Ячейки как Тег'"]
        KO_Trans["msgstr '셀 텍스트를 태그로 추가'"]
        ZH_Trans["msgstr '将单元格文本添加为标签'"]
    end

    subgraph "Code Entity Space"
        POT["ts.pot (Template)"]
        PO["translations/LANG/ts.po"]
        MO["translations/LANG/ts.mo"]
        TSApp["TSApp::OnInit"]
        Gettext["wxGetTranslation / _()"]
    end

    POT -- "msginit" --> PO
    UserStrings -- "xgettext" --> POT
    DE_Trans -- "Manual Edit" --> PO
    RU_Trans -- "Manual Edit" --> PO
    KO_Trans -- "Manual Edit" --> PO
    ZH_Trans -- "Manual Edit" --> PO
    
    PO -- "msgfmt" --> MO
    MO -- "LoadCatalog" --> TSApp
    TSApp -- "Runtime Lookup" --> Gettext
```

Sources: [TS/translations/de/ts.po:37-38](), [TS/translations/ru_RU/ts.po:41-42](), [TS/translations/ko/ts.po:38-39](), [TS/translations/zh_CN/ts.po:38-39](), [src/pot_update.sh:1-10]()

## Translation Metadata and Plural Rules

Supported languages often require specific handling for plural forms, particularly Russian. These rules are defined in the `.po` headers.

### Plural Form Definitions

| Language | Plural Forms Definition |
|----------|-------------------------|
| Russian (`ru_RU`) | `nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);` |
| German (`de`) | Default (Implicit) |
| Korean (`ko`) | Default (Implicit) |
| Chinese (`zh_CN`) | Default (Implicit) |

Sources: [TS/translations/ru_RU/ts.po:19](), [TS/translations/de/ts.po:19-20](), [TS/translations/ko/ts.po:21-23](), [TS/translations/zh_CN/ts.po:21-23]()

### Language-Specific Translation Examples

| Original String (`msgid`) | German (`de`) | Russian (`ru_RU`) | Korean (`ko`) | Chinese (`zh_CN`) |
|---------------------------|---------------|-------------------|---------------|-------------------|
| `%d cell(s)` | `%d Zelle(n)` | `%d ячейка(и)` | `%d셀` | `%d 个单元格` |
| `&File` | `&Datei` | `&Файл` | `파일(&F)` | `文件(&F)` |
| `&Save` | `&Speichern` | `Сохранить` | `저장(&S)` | `保存(&S)` |
| `&Undo` | `&Rückgängig machen` | `Отменить` | `실행 취소(&U)` | `撤销(&U)` |

Sources: [TS/translations/de/ts.po:19-203](), [TS/translations/ru_RU/ts.po:24-208](), [TS/translations/ko/ts.po:22-204](), [TS/translations/zh_CN/ts.po:22-198]()

## System Integration and Loading

The application identifies and loads these languages during initialization. The directory structure is critical for the `wxLocale` system to find the compiled `.mo` files.

Title: Localization Loading Sequence
```mermaid
graph LR
    subgraph "System Initialization"
        Init["TSApp::OnInit()"]
        Config["wxConfig::Read('language')"]
    end

    subgraph "File System"
        LDir["TS/translations/"]
        MOFile["LANG/ts.mo"]
    end

    subgraph "Code Entities"
        Locale["wxLocale Class"]
        Catalog["AddCatalog('ts')"]
    end

    Init --> Config
    Config --> Locale
    Locale -- "Search Path" --> LDir
    LDir --> MOFile
    MOFile --> Catalog
```

Sources: [TS/translations/de/ts.mo:1-10](), [TS/translations/ru_RU/ts.mo:1-10](), [TS/translations/ko/ts.mo:1-10](), [TS/translations/fr_FR/ts.mo:1-10](), [TS/translations/it/ts.mo:1-10](), [TS/translations/zh_CN/ts.mo:1-10]()

## Localized Documentation and Tutorials

Some languages provide localized versions of the interactive tutorial and help documentation to assist non-English speaking users.

*   **Russian:** Includes a localized tutorial `TS/examples/tutorial-ru.cts` and specific localization guidance in `TS/translations/ru_RU/help_localization.md`. Maintenance scripts like `TS/translations/ru_RU/compile.sh` and `TS/translations/ru_RU/merge.sh` are also provided. [TS/examples/tutorial-ru.cts:1-5](), [TS/translations/ru_RU/help_localization.md:1-10](), [TS/translations/ru_RU/compile.sh:1-5](), [TS/translations/ru_RU/merge.sh:1-5]()
*   **Korean:** Includes a localized tutorial `TS/examples/contrib/intro-ko.cts` and a Unicode test file `TS/examples/unicode_test-ko.cts`. [TS/examples/unicode_test-ko.cts:1-5](), [TS/examples/contrib/intro-ko.cts:1-5]()
*   **Traditional Chinese:** Support includes batch files for maintenance: `TS/translations/zh_TW/merge.bat` and `TS/translations/zh_TW/compile.bat`, alongside a localized tutorial `TS/examples/tutorial-zh_TW.cts`. [TS/translations/zh_TW/merge.bat:1-5](), [TS/translations/zh_TW/compile.bat:1-5](), [TS/examples/tutorial-zh_TW.cts:1-5]()

Sources: [TS/examples/tutorial-ru.cts:1-5](), [TS/translations/ru_RU/help_localization.md:1-10](), [TS/examples/unicode_test-ko.cts:1-5](), [TS/examples/contrib/intro-ko.cts:1-5](), [TS/translations/zh_TW/merge.bat:1-5](), [TS/translations/zh_TW/compile.bat:1-5](), [TS/examples/tutorial-zh_TW.cts:1-5]()

---

# Page: Translation Workflow

# Translation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/tutorial-pt_BR.cts
- TS/translations/de/compile.bat
- TS/translations/de/merge.bat
- TS/translations/fr_FR/compile.bat
- TS/translations/fr_FR/compile.sh
- TS/translations/fr_FR/merge.bat
- TS/translations/fr_FR/merge.sh
- TS/translations/it/compile.bat
- TS/translations/it/merge.bat
- TS/translations/ko/compile.bat
- TS/translations/ko/merge.bat
- TS/translations/pt_BR/compile.bat
- TS/translations/pt_BR/merge.bat
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot
- TS/translations/zh_CN/compile.bat
- TS/translations/zh_CN/merge.bat

</details>



This document explains the step-by-step process for managing translations in TreeSheets, covering how to extract translatable strings, create new language translations, update existing translations, and integrate them into the application.

## Overview

TreeSheets utilizes the GNU gettext system for internationalization and localization. The workflow involves extracting translatable strings from source code into template files, creating language-specific translation files, and compiling them into binary format for runtime use. All translation files are located in the `TS/translations/` directory [TS/translations/readme_translations.txt:1]().

## File Structure and Organization

### Translation File Types

The translation system uses three main file types to bridge the gap between source code and the user interface [TS/translations/readme_translations.txt:3-12]():

| File Type | Extension | Purpose | Location |
|-----------|-----------|---------|----------|
| Template | `.pot` | Master template containing all extractable strings from source | `TS/translations/ts.pot` |
| Translation Source | `.po` | Human-readable text files containing English `msgid` and localized `msgstr` | `TS/translations/{lang}/ts.po` |
| Compiled Translation | `.mo` | Binary files used by the application at runtime for high-performance lookup | `TS/translations/{lang}/ts.mo` |

### Directory Structure

The repository organizes translations by language code. Each language folder contains scripts to automate the local update and compilation process [TS/translations/ko/merge.bat:1](), [TS/translations/it/compile.bat:1]().

```mermaid
graph TD
    translations["TS/translations/"]
    pot["ts.pot"]
    readme["readme_translations.txt"]
    pt_br["pt_BR/"]
    ko["ko/"]
    de["de/"]
    zh_cn["zh_CN/"]
    it["it/"]
    fr_fr["fr_FR/"]
    
    pt_po["ts.po"]
    pt_mo["ts.mo"]
    pt_compile["compile.bat"]
    pt_merge["merge.bat"]
    
    ko_po["ts.po"]
    ko_mo["ts.mo"]
    ko_compile["compile.bat"]
    ko_merge["merge.bat"]
    
    translations --> pot
    translations --> readme
    translations --> pt_br
    translations --> ko
    translations --> de
    translations --> zh_cn
    translations --> it
    translations --> fr_fr
    
    pt_br --> pt_po
    pt_br --> pt_mo
    pt_br --> pt_compile
    pt_br --> pt_merge
    
    ko --> ko_po
    ko --> ko_mo
    ko --> ko_compile
    ko --> ko_merge
```

**Translation Directory Structure**

Sources: [TS/translations/readme_translations.txt:1-25](), [TS/translations/ko/merge.bat:1](), [TS/translations/it/compile.bat:1](), [TS/translations/pt_BR/ts.po:1-20]()

## Complete Translation Workflow

### Primary Workflow Process

The process of moving from source code strings to a localized UI follows a specific pipeline using `gettext` utilities.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    en_strings["English Strings in Code\n_('String')"]
    trans_ui["Localized UI Strings\n(e.g. pt_BR, de, zh_CN)"]
    end

    subgraph "Code Entity Space"
    source["Source Code\n(tsframe.h, document.h, etc.)"]
    genpot["genpot.bat\n(calls xgettext)"]
    pot["ts.pot\n(Template)"]
    msginit["msginit --input ts.pot"]
    po["ts.po\n(Portable Object)"]
    msgfmt["msgfmt --output-file=ts.mo"]
    mo["ts.mo\n(Machine Object)"]
    end

    source --> genpot
    en_strings -.-> source
    genpot --> pot
    pot --> msginit
    msginit --> po
    po --> msgfmt
    msgfmt --> mo
    mo -.-> trans_ui
```

**Primary Translation Workflow**

Sources: [TS/translations/readme_translations.txt:3-14](), [TS/translations/ts.pot:1-18](), [TS/translations/pt_BR/ts.po:1-20]()

### Update Workflow Process

When the source code is modified, existing translations must be synchronized with the new template without losing existing work.

```mermaid
flowchart TD
    newsource["Updated Source Code"]
    genpot["genpot.bat"]
    newpot["Updated ts.pot"]
    
    merge["msgmerge --update\n(merge.bat)"]
    updatedpo["Updated lang/ts.po\nwith new/fuzzy strings"]
    translate["Manual Translation\n(e.g. via Poedit)"]
    recompile["msgfmt\n(compile.bat)"]
    newmo["Updated lang/ts.mo"]
    
    newsource --> genpot
    genpot --> newpot
    newpot --> merge
    merge --> updatedpo
    updatedpo --> translate
    translate --> updatedpo
    updatedpo --> recompile
    recompile --> newmo
```

**Translation Update Workflow**

Sources: [TS/translations/readme_translations.txt:10-24](), [TS/translations/ko/merge.bat:1](), [TS/translations/de/compile.bat:1]()

## Tools and Commands

### String Extraction

The main template file `ts.pot` is updated by extracting strings from the source code. This is typically handled by `genpot.bat` [TS/translations/readme_translations.txt:10-11](). The extraction focuses on strings wrapped in translation macros (usually `_()`).

### Language Initialization

To create a translation for a new language, use the `msginit` command within the `TS/translations` directory [TS/translations/readme_translations.txt:13-14]():

```sh
msginit --input ts.pot --locale=lang --output=lang/ts.po
```

- **ISO 639-1**: Use 2-letter codes for general languages (e.g., `it`, `de`, `ko`) [TS/translations/readme_translations.txt:15]().
- **Regional Variants**: Use 5-letter combinations for specific regions (e.g., `pt_BR`, `zh_CN`) [TS/translations/readme_translations.txt:16-17]().

### Translation Compilation

Translations are compiled into binary `.mo` files using `msgfmt`. Each language directory contains a `compile.bat` for this purpose [TS/translations/it/compile.bat:1](), [TS/translations/zh_CN/compile.bat:1](), [TS/translations/de/compile.bat:1](), [TS/translations/ko/compile.bat:1]().

```batch
..\..\..\TreeSheets\gettext_bin\msgfmt --output-file=ts.mo ts.po
```

Sources: [TS/translations/zh_CN/compile.bat:1](), [TS/translations/de/compile.bat:1](), [TS/translations/it/compile.bat:1](), [TS/translations/ko/compile.bat:1]()

### Translation Updates (Merging)

When `ts.pot` is updated with new strings, existing `.po` files are synchronized using `msgmerge`. This is automated via `merge.bat` in the language subdirectories [TS/translations/ko/merge.bat:1]():

```batch
..\..\..\TreeSheets\gettext_bin\msgmerge --update --backup=numbered ts.po ../ts.pot
```

## Translation File Format

### PO Translation Structure

The `.po` file maps English source strings (`msgid`) to the target language (`msgstr`). It includes metadata such as the project version, report address, and character encoding (UTF-8) [TS/translations/pt_BR/ts.po:7-21]().

```gettext
#, c-format
msgid "%d cell(s)"
msgstr "%d célula(s)"

msgid "&About..."
msgstr "&Sobre o TreeSheets"
```

Sources: [TS/translations/pt_BR/ts.po:23-39](), [TS/translations/ts.pot:20-32]()

## Tutorial Localization

TreeSheets supports localized interactive tutorials stored as `.cts` files in the `TS/examples/` directory. These files contain the translated grid structure and instructions for users [TS/examples/tutorial-pt_BR.cts:1]().

```mermaid
graph LR
    subgraph "Natural Language Space"
    en_tut["tutorial.cts\n(English Instructions)"]
    pt_tut["tutorial-pt_BR.cts\n(Portuguese Instructions)"]
    end

    subgraph "Code Entity Space"
    load["Document::Load\n(Serialization)"]
    tsff["TSFF Header\n(File Format)"]
    end

    en_tut --> tsff
    pt_tut --> tsff
    tsff --> load
```

**Tutorial Localization Mapping**

These documents include embedded binary data, such as localized images and the recursive grid structure required for the interactive tutorial experience [TS/examples/tutorial-pt_BR.cts:1-14](). Complementary HTML documentation is also localized (e.g., `TS/docs/tutorial-pt_BR.html`) [TS/docs/tutorial-pt_BR.html:1-52]().

## Best Practices

1. **Preserve Accelerators**: Maintain the `&` character in menu strings to define keyboard shortcuts (e.g., `&File` to `&Arquivo`) [TS/translations/pt_BR/ts.po:79-80]().
2. **Format Specifiers**: Ensure that format specifiers like `%d` or `%s` are preserved exactly as they appear in the `msgid` to prevent application crashes [TS/translations/pt_BR/ts.po:23-25]().
3. **Encoding**: Always use UTF-8 encoding for `.po` files to ensure all international characters render correctly [TS/translations/pt_BR/ts.po:18]().
4. **Tooling**: Use specialized editors like **Poedit** which handle the metadata and compilation automatically [TS/translations/pt_BR/ts.po:21]().

Sources: [TS/translations/readme_translations.txt:1-25](), [TS/translations/pt_BR/ts.po:1-300](), [TS/docs/tutorial-pt_BR.html:50-70](), [TS/examples/tutorial-pt_BR.cts:1-14]()

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/script_reference.html
- src/lobster_impl.cpp
- src/script_interface.h
- src/treesheets_impl.h

</details>



The scripting system provides automation capabilities for TreeSheets through the Lobster programming language. It enables users to create scripts that can manipulate documents, navigate cell hierarchies, modify content, and perform complex data processing tasks.

For information about the data model that scripts operate on, see [Grid and Cell Architecture](#3.1). For details about the application's core document management, see [Document Management](#2.2).

## Architecture Overview

The scripting system consists of three main layers: the Lobster runtime, a bridge interface, and the TreeSheets implementation. Scripts written in Lobster call native functions that are implemented by TreeSheets to manipulate documents.

**Scripting System Architecture**
```mermaid
graph TB
    subgraph "Lobster Runtime"
        [LobsterVM]
        [LobsterCompiler]
        [NativeRegistry]
    end
    
    subgraph "Bridge Layer"
        ["ScriptInterface (Abstract)"]
        ["AddTreeSheets() Registry"]
        ["script::si (Global Pointer)"]
    end
    
    subgraph "TreeSheets Implementation"
        ["TreeSheetsScriptImpl"]
        ["Document"]
        ["Cell"]
        ["Grid"]
    end
    
    subgraph "Script Files"
        ["User Scripts (.lobster)"]
        ["std.lobster"]
    end
    
    "User Scripts (.lobster)" --> [LobsterCompiler]
    "std.lobster" --> [LobsterCompiler]
    [LobsterCompiler] --> [LobsterVM]
    [LobsterVM] --> [NativeRegistry]
    [NativeRegistry] --> "AddTreeSheets() Registry"
    "AddTreeSheets() Registry" --> "script::si (Global Pointer)"
    "script::si (Global Pointer)" --> ["ScriptInterface (Abstract)"]
    ["ScriptInterface (Abstract)"] --> ["TreeSheetsScriptImpl"]
    ["TreeSheetsScriptImpl"] --> ["Document"]
    ["TreeSheetsScriptImpl"] --> ["Cell"]
    ["TreeSheetsScriptImpl"] --> ["Grid"]
```

Sources: [src/treesheets_impl.h:1-53](), [src/lobster_impl.cpp:1-13](), [src/script_interface.h:1-48]()

**Script Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant MyFrame["MyFrame"]
    participant TSImpl["TreeSheetsScriptImpl"]
    participant LobsterVM["Lobster VM"]
    participant Doc["Document"]
    
    User->>MyFrame: "Execute Script"
    MyFrame->>TSImpl: "ScriptRun(filename)"
    TSImpl->>TSImpl: "SwitchToCurrentDocument()"
    TSImpl->>LobsterVM: "RunLobster(filename)"
    LobsterVM->>TSImpl: "si->SetText(string_view)"
    TSImpl->>TSImpl: "AddUndoIfNecessary()"
    TSImpl->>Doc: "AddUndo(lowestcommonancestor)"
    TSImpl->>Doc: "Modify Cell::text"
    LobsterVM->>TSImpl: "Return"
    TSImpl->>Doc: "UpdateLayout() & Refresh()"
    TSImpl->>MyFrame: "Return Error String"
```

Sources: [src/treesheets_impl.h:14-53](), [src/lobster_impl.cpp:13-184]()

## 7.1 Lobster Integration

The Lobster integration layer handles script compilation, execution, and native function registration. The integration utilizes a `NativeRegistry` [src/lobster_impl.cpp:13-13]() to bind C++ methods to Lobster functions under the `ts` namespace.

For details, see [Lobster Integration](#7.1).

### Native Function Registration

TreeSheets functions are exposed to Lobster scripts through the native function registry `nfr` inside `AddTreeSheets` [src/lobster_impl.cpp:13-13](). Each function is registered with type signatures and documentation:

```cpp
nfr("goto_root", "", "", "",
    "makes the root of the document the current cell. this is the default at the start "
    "of any script, so this function is only needed to return there.",
    [](StackPtr &, VM &) {
        si->GoToRoot();
        return NilVal();
    });
```

The registration pattern includes:
- **Function name**: Prefixed with `ts.` in scripts.
- **Signatures**: Parameter names and types (e.g., "I" for Int, "S" for String, "F}:4" for float4/color, "B" for Boolean) [src/lobster_impl.cpp:128-134]().
- **Implementation**: Lambda implementation calling the `si` (`ScriptInterface`) pointer [src/lobster_impl.cpp:11-11]().

Sources: [src/lobster_impl.cpp:13-184](), [src/script_interface.h:50-53]()

## 7.2 Script Interface

The `ScriptInterface` abstract class [src/script_interface.h:6-48]() defines the contract between the Lobster runtime and TreeSheets. The `TreeSheetsScriptImpl` class [src/treesheets_impl.h:1-1]() provides the concrete implementation that manipulates TreeSheets documents and manages the undo stack during script execution.

For details, see [Script Interface](#7.2).

### Navigation and Mutation

Scripts can navigate through the document hierarchy and modify content using a cursor-based approach maintained in `TreeSheetsScriptImpl` via the `current` cell pointer [src/treesheets_impl.h:3-3]():

| Category | Key Methods | Implementation |
|----------|-------------|----------------|
| **Navigation** | `GoToRoot`, `GoToParent`, `GoToChild`, `GoToColumnRow` | [src/treesheets_impl.h:64-105]() |
| **Content** | `GetText`, `SetText`, `GetNote`, `SetNote` | [src/treesheets_impl.h:107-123]() |
| **Structure** | `CreateGrid`, `InsertColumn`, `InsertRow`, `Delete` | [src/treesheets_impl.h:125-155]() |
| **Visuals** | `SetBackgroundColor`, `SetTextColor`, `SetRelativeSize`, `SetStyle` | [src/treesheets_impl.h:157-193]() |

### Undo Management

The scripting system automatically handles undo state via `AddUndoIfNecessary` [src/treesheets_impl.h:14-28](). It tracks a `lowestcommonancestor` [src/treesheets_impl.h:4-4]() to ensure that multiple changes within the same sub-tree only trigger a single undo generation where appropriate, preventing redundant undo states [src/treesheets_impl.h:17-27](). When a modification occurs, it calls `document->AddUndo(lowestcommonancestor, ...)` [src/treesheets_impl.h:33-33]().

Sources: [src/treesheets_impl.h:14-34](), [src/script_interface.h:6-48]()

## 7.3 Script API Reference

The scripting API provides a comprehensive set of functions for interacting with every aspect of a TreeSheets document. This includes cell text, grid structure, styling, and even user interaction via file dialogs.

For details, see [Script API Reference](#7.3).

### Example API Usage

The following table highlights common functions available to scripts as documented in the auto-generated reference:

| Function | Lobster Signature | Description |
|----------|-------------------|-------------|
| `ts.get_text` | `() -> string` | Gets the text of the current cell [src/lobster_impl.cpp:76-77]() |
| `ts.set_text` | `(text: string)` | Sets the text of the current cell [src/lobster_impl.cpp:82-86]() |
| `ts.num_children` | `() -> int` | Returns total children (rows * columns) [src/lobster_impl.cpp:47-50]() |
| `ts.selection` | `() -> int2, int2` | Returns (size) and (position) of selection [src/lobster_impl.cpp:56-62]() |
| `ts.set_style_bits` | `(stylebits: int)` | Sets bold(1), italic(2), fixed(4), etc. [src/lobster_impl.cpp:159-165]() |
| `ts.load_document` | `(filename: string) -> int` | Loads a document and makes it active [src/lobster_impl.cpp:185-189]() |

Sources: [TS/docs/script_reference.html:10-109](), [src/lobster_impl.cpp:14-184]()

---

# Page: Lobster Integration

# Lobster Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- TS/docs/script_reference.html
- platform/osx/Info.plist
- src/lobster_impl.cpp
- src/script_interface.h
- src/treesheets_impl.h

</details>



## Purpose and Scope

This page documents how the Lobster scripting language VM is integrated into TreeSheets, including initialization, native function registration, and script execution. This covers the low-level integration mechanics and the bridge between Lobster's runtime and TreeSheets' C++ codebase.

The Lobster integration allows users to programmatically manipulate TreeSheets documents using the Lobster language. It is managed via the `ENABLE_LOBSTER` CMake option [CMakeLists.txt:23-23]().

For details on the abstract `ScriptInterface` API and its implementation in `TreeSheetsScriptImpl`, see Script Interface. For a complete reference of available script functions, see Script API Reference.

**Sources:** [src/treesheets_impl.h:1-231](), [src/lobster_impl.cpp:1-271]()

---

## Integration Architecture

The Lobster integration consists of four layers that bridge user scripts to TreeSheets' data model.

### System Architecture Diagram
```mermaid
graph TB
    subgraph ScriptLayer["Script Execution Layer"]
        LobsterScript["*.lobster files"]
    end
    
    subgraph RuntimeLayer["Runtime Layer"]
        VM["lobster::VM"]
        Compiler["Compile()"]
        TCC["RunTCC()"]
    end
    
    subgraph NativeLayer["Native Function Layer"]
        NativeRegistry["NativeRegistry natreg"]
        AddTreeSheets["AddTreeSheets(NativeRegistry&)"]
        NFRCalls["nfr() registration calls"]
    end
    
    subgraph InterfaceLayer["Interface Layer"]
        SI["script::si (ScriptInterface*)"]
        TSSI["TreeSheetsScriptImpl tssi"]
    end
    
    subgraph AppLayer["Application Layer"]
        Document["Document* document"]
        Cell["Cell* current"]
    end
    
    LobsterScript --> Compiler
    Compiler --> TCC
    TCC --> VM
    VM --> NativeRegistry
    NativeRegistry --> AddTreeSheets
    AddTreeSheets --> NFRCalls
    NFRCalls --> SI
    SI --> TSSI
    TSSI --> Document
    TSSI --> Cell
    
    InitLobster["InitLobster()"] -.initializes.-> NativeRegistry
    InitLobster -.sets.-> SI
    
    RunLobster["RunLobster()"] -.triggers.-> Compiler
```

**Description:** The integration uses a layered architecture where Lobster scripts are compiled via `Compile()` and executed by `RunTCC()` with the `lobster::VM` [src/lobster_impl.cpp:241-254](). The VM invokes native functions registered in the global `NativeRegistry natreg` by `AddTreeSheets()` [src/lobster_impl.cpp:13-224](). These native functions delegate to `script::si` (the global `ScriptInterface*`), which points to the static `TreeSheetsScriptImpl tssi` instance that manipulates `Document*` and `Cell*` structures [src/treesheets_impl.h:1-4]().

**Sources:** [src/lobster_impl.cpp:241-254](), [src/treesheets_impl.h:226-230](), [src/lobster_impl.cpp:9-11]()

---

## Initialization Sequence

Lobster integration is initialized when TreeSheets starts up. The initialization establishes the VM environment, registers native functions, and prepares the file loading mechanism.

### Initialization Flow
```mermaid
sequenceDiagram
    participant TS as TSApp::OnInit
    participant Init as ScriptInit()
    participant InitL as InitLobster()
    participant Platform as InitPlatform()
    participant Reg as RegisterBuiltin()
    participant Core as RegisterCoreLanguageBuiltins()
    participant TSSI as TreeSheetsScriptImpl

    TS->>Init: ScriptInit(GetDataPath('scripts/'))
    Init->>TSSI: create tssi instance
    Init->>InitL: InitLobster(&tssi, paths, ...)
    InitL->>InitL: set script::si = _si
    InitL->>InitL: min_output_level = OUTPUT_PROGRAM
    InitL->>Platform: InitPlatform(exefilepath, ...)
    Note over Platform: Sets up file system,<br/>custom loader
    InitL->>Reg: RegisterBuiltin(natreg, "ts", "treesheets", AddTreeSheets)
    Note over Reg: Registers TreeSheets<br/>namespace and functions
    InitL->>Core: RegisterCoreLanguageBuiltins(natreg)
    Note over Core: Registers built-in<br/>Lobster functions
    InitL-->>Init: return error string (or "")
    Init-->>TS: return error
```

**Description:** The initialization process creates a global `TreeSheetsScriptImpl` instance (`tssi`), initializes the Lobster platform layer with a custom file loader, registers TreeSheets-specific functions under the `ts` namespace, and registers Lobster's core language builtins [src/lobster_impl.cpp:228-239](). Note that Lobster is disabled on Windows ARM64 builds because `tinycc` does not fully support that platform [.github/workflows/build.yml:83-83]().

**Sources:** [src/treesheets_impl.h:228-230](), [src/lobster_impl.cpp:228-239](), [.github/workflows/build.yml:83-83]()

---

## Initialization Components

### InitLobster Function

The `InitLobster()` function is the entry point for setting up Lobster integration:

| Component | Description | Location |
|-----------|-------------|----------|
| `script::si` | Global `ScriptInterface*` set to `_si` parameter | [src/lobster_impl.cpp:11](), [src/lobster_impl.cpp:230]() |
| `min_output_level` | Set to `OUTPUT_PROGRAM` to suppress debug output | [src/lobster_impl.cpp:231]() |
| `InitPlatform()` | Configures Lobster platform with `TreeSheetsLoader` | [src/lobster_impl.cpp:234]() |
| `RegisterBuiltin()` | Registers `"ts"` namespace via `AddTreeSheets` | [src/lobster_impl.cpp:235]() |
| `RegisterCoreLanguageBuiltins()` | Registers standard Lobster builtins | [src/lobster_impl.cpp:236]() |

Function signature: `std::string InitLobster(ScriptInterface *_si, const char *exefilepath, const char *auxfilepath, bool from_bundle, FileLoader sl)` [src/lobster_impl.cpp:228-229]().

### Global State

| Variable | Type | Location | Purpose |
|----------|------|----------|---------|
| `script::si` | `ScriptInterface*` | [src/lobster_impl.cpp:11]() | Points to active `TreeSheetsScriptImpl` instance | 
| `script::natreg` | `NativeRegistry` | [src/lobster_impl.cpp:226]() | Registry for native function bindings |
| `tssi` | `TreeSheetsScriptImpl` | [src/treesheets_impl.h:226]() | Static instance implementing `ScriptInterface` |

**Sources:** [src/lobster_impl.cpp:11](), [src/lobster_impl.cpp:226](), [src/treesheets_impl.h:226]()

---

## Native Function Registration

The `AddTreeSheets` function registers all TreeSheets-specific functions into Lobster's native function registry. This creates the `ts` namespace accessible from Lobster scripts.

### Registration Mechanism
```mermaid
graph LR
    AddTreeSheets["AddTreeSheets(NativeRegistry& nfr)"]
    NFR_Call["nfr(name, args, argTypes, retTypes, doc, lambda)"]
    Lambda["Lambda: [](StackPtr&, VM&, ...)"]
    SI_Method["script::si->Method()"]
    
    AddTreeSheets --> NFR_Call
    NFR_Call --> Lambda
    Lambda --> SI_Method
```

**Description:** Each native function is registered via `nfr()` calls with name, argument names, argument types, return types, documentation, and a lambda that invokes the corresponding `script::si->Method()` [src/lobster_impl.cpp:13-224]().

**Sources:** [src/lobster_impl.cpp:13-224]()

### NFR Call Pattern

The `nfr()` function signature used in `lobster_impl.cpp`:

| Parameter | Type | Example |
|-----------|------|---------|
| Function name | `const char*` | `"goto_root"` [src/lobster_impl.cpp:14]() |
| Argument names | `const char*` | `"n"` (empty `""` for no args) [src/lobster_impl.cpp:64]() |
| Argument types | `const char*` | `"I"` (int), `"S"` (string) [src/lobster_impl.cpp:64](), [src/lobster_impl.cpp:82]() |
| Return types | `const char*` | `"I"` (int), `""` (void) [src/lobster_impl.cpp:28](), [src/lobster_impl.cpp:14]() |
| Documentation | `const char*` | Description string [src/lobster_impl.cpp:15-16]() |
| Implementation | Lambda | `[](StackPtr&, VM&, ...) { ... }` [src/lobster_impl.cpp:17-20]() |

**Sources:** [src/lobster_impl.cpp:14-224]()

---

## Registered Function Categories

### Navigation and Query Functions

These functions manage the script's "current cell" pointer within the TreeSheets document.

| Lobster Function | C++ Method | Description |
|------------------|------------|-------------|
| `ts.goto_root()` | `GoToRoot()` | Resets current cell to document root [src/lobster_impl.cpp:14-20]() |
| `ts.goto_view()` | `GoToView()` | Sets current cell to the user's current zoom root [src/lobster_impl.cpp:22-26]() |
| `ts.goto_parent()` | `GoToParent()` | Moves up the hierarchy [src/lobster_impl.cpp:41-45]() |
| `ts.goto_child(n)` | `GoToChild(int)` | Moves to nth child in sub-grid [src/lobster_impl.cpp:64-68]() |
| `ts.num_children()` | `NumChildren()` | Returns rows * columns of sub-grid [src/lobster_impl.cpp:47-50]() |

### Content Manipulation

Functions that read or modify cell data and appearance.

| Lobster Function | C++ Method | Description |
|------------------|------------|-------------|
| `ts.get_text()` | `GetText()` | Returns cell text as UTF-8 [src/lobster_impl.cpp:76-77]() |
| `ts.set_text(s)` | `SetText(string_view)` | Updates cell text and handles undo [src/lobster_impl.cpp:82-86]() |
| `ts.create_grid(x, y)` | `CreateGrid(int, int)` | Adds a sub-grid to current cell [src/lobster_impl.cpp:94-99]() |
| `ts.set_background_color(c)` | `SetBackgroundColor(uint)` | Updates cell color [src/lobster_impl.cpp:122-126]() |

**Sources:** [src/lobster_impl.cpp:14-126]()

---

## Script Execution Flow

The `RunLobster` function handles compilation and execution of Lobster scripts:

### Execution Sequence
```mermaid
sequenceDiagram
    participant App as TreeSheetsScriptImpl
    participant Run as RunLobster()
    participant Compile as Compile()
    participant TCC as RunTCC()
    participant VM as Lobster VM
    participant Native as Native Functions
    participant SI as ScriptInterface

    App->>Run: RunLobster(filename, code, dump_builtins)
    Run->>Compile: Compile(natreg, filename, code, bytecode, ...)
    Note over Compile: Parse and compile<br/>Lobster source
    Compile-->>Run: bytecode
    Run->>TCC: RunTCC(natreg, bytecode, ...)
    TCC->>VM: Execute bytecode
    VM->>Native: Call registered function
    Native->>SI: Call interface method
    SI-->>Native: Return value
    Native-->>VM: Return value
    VM-->>TCC: Execution result
    TCC-->>Run: Result / error
    Run-->>App: Error string (or "")
```

**Description:** Script execution involves compiling the Lobster source to bytecode, then running it via TCC (Tiny C Compiler) integration [src/lobster_impl.cpp:241-254](). The VM calls registered native functions, which delegate to `ScriptInterface` methods that manipulate TreeSheets data structures.

**Sources:** [src/lobster_impl.cpp:241-254](), [src/treesheets_impl.h:36-53]()

### ScriptRun Method

`TreeSheetsScriptImpl::ScriptRun()` orchestrates script execution context:

1. **Context Setup**: Calls `SwitchToCurrentDocument()` to set `document` and reset `current` to root [src/treesheets_impl.h:37]().
2. **Execution**: Calls `RunLobster(filename, {}, dump_builtins)` [src/treesheets_impl.h:44]().
3. **Cleanup**: Resets document layout cache via `document->root->ResetChildren()` and triggers a canvas refresh [src/treesheets_impl.h:46-48]().
4. **State Reset**: Clears internal document/current pointers [src/treesheets_impl.h:50-51]().

**Sources:** [src/treesheets_impl.h:36-53]()

---

## Data Flow Through Integration

### Text Update Data Flow
```mermaid
graph TB
    Script["ts.set_text('Hello')"]
    Lambda["nfr() lambda captures Value s"]
    SI_Call["script::si->SetText(s.sval()->strv())"]
    TSSI_Method["TreeSheetsScriptImpl::SetText(string_view t)"]
    Undo["AddUndoIfNecessary()"]
    Cell_Update["current->text.t = wxString::FromUTF8(t)"]
    
    Script --> Lambda
    Lambda --> SI_Call
    SI_Call --> TSSI_Method
    TSSI_Method --> Undo
    TSSI_Method --> Cell_Update
    
    Undo --> LCA["Check lowestcommonancestor"]
    Undo --> Add["document->AddUndo(lowestcommonancestor)"]
```

**Description:** Script calls `ts.set_text()` → registered lambda extracts `Value` from stack → calls `script::si->SetText()` → delegates to `TreeSheetsScriptImpl::SetText()` → calls `AddUndoIfNecessary()` to track undo state → updates `current->text.t` with UTF8 conversion [src/lobster_impl.cpp:82-86](), [src/treesheets_impl.h:110-115]().

**Sources:** [src/lobster_impl.cpp:82-86](), [src/treesheets_impl.h:110-115](), [src/treesheets_impl.h:14-28]()

---

## Debugging and Documentation

### Builtin Documentation
The system can auto-generate documentation for all `ts.*` functions. `TSDumpBuiltinDoc()` invokes `DumpBuiltinDoc(natreg, true)` which outputs the script reference [src/lobster_impl.cpp:256](). The generated reference is available in the documentation folder [TS/docs/script_reference.html:1-109]().

### Lobster Runtime Stubs
Required stubs for Lobster integration:
* `EnginePreInit`: Returns default file loader [src/lobster_impl.cpp:262-265]().
* `GLFrame`: Empty stub (graphics not used in scripts) [src/lobster_impl.cpp:269]().
* `BreakPoint`: Empty stub for VM debugger [src/lobster_impl.cpp:270]().

**Sources:** [src/lobster_impl.cpp:256-271](), [TS/docs/script_reference.html:1-109]()

---

# Page: Script Interface

# Script Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/script_reference.html
- src/lobster_impl.cpp
- src/script_interface.h
- src/treesheets_impl.h

</details>



## Purpose and Scope

The Script Interface establishes an abstraction layer between the Lobster scripting engine and TreeSheets' internal `Document` and `Cell` structures. The `ScriptInterface` base class [src/script_interface.h:6-48]() defines a pure virtual API contract, implemented by `TreeSheetsScriptImpl` [src/treesheets_impl.h:1-205](), which manipulates the document hierarchy through a "current cell" pointer navigation model.

This architecture decouples Lobster native functions [src/lobster_impl.cpp:13-215]() from TreeSheets internals, enabling scripts to perform document operations without direct access to application classes. The implementation includes undo batching optimization to prevent scripts from creating excessive undo entries when modifying multiple cells.

Related pages: [7.1 Lobster Integration]() for VM initialization, [7.3 Script API Reference]() for complete function documentation.

## Architecture Overview

TreeSheets uses an implementation of the Bridge pattern to connect the scripting environment with the core application.

Title: Bridge Architecture for Scripting
```mermaid
graph TB
    LobsterScript["Lobster Script<br/>(.lobster file)"]
    NativeFuncs["AddTreeSheets()<br/>Native Function Registry<br/>(ts.* namespace)"]
    ScriptIntf["ScriptInterface<br/>(src/script_interface.h)"]
    TSImpl["TreeSheetsScriptImpl<br/>(src/treesheets_impl.h)"]
    Document["Document<br/>(document: Document*)"]
    CurrentCell["current: Cell*<br/>(navigation pointer)"]
    Grid["Grid"]
    System["System<br/>(sys singleton)"]
    LCA["lowestcommonancestor: Cell*<br/>(undo tracking)"]
    
    LobsterScript -->|"calls"| NativeFuncs
    NativeFuncs -->|"invokes via si->"| ScriptIntf
    ScriptIntf <|..|"implements"| TSImpl
    TSImpl -->|"document->"| Document
    TSImpl -->|"current->"| CurrentCell
    TSImpl -->|"lowestcommonancestor->"| LCA
    Document -->|"owns root"| CurrentCell
    CurrentCell -->|"grid->"| Grid
    TSImpl -->|"sys->"| System
```

**Abstraction Pattern**: `ScriptInterface` [src/script_interface.h:6-48]() defines pure virtual methods representing all script operations. `TreeSheetsScriptImpl` [src/treesheets_impl.h:1-205]() implements these methods by manipulating `Document` and `Cell` objects via three key pointers: `document`, `current`, and `lowestcommonancestor`. Native functions registered in `AddTreeSheets()` [src/lobster_impl.cpp:13-215]() invoke methods through the global `si` pointer [src/lobster_impl.cpp:11]().

Sources: [src/script_interface.h:1-55](), [src/treesheets_impl.h:1-205](), [src/lobster_impl.cpp:9-215]()

## ScriptInterface Abstract Base Class

The `ScriptInterface` class defines the contract for all script operations through pure virtual methods:

| Method Category | Methods | Purpose |
|----------------|---------|---------|
| **Navigation** | `GoToRoot()`, `GoToView()`, `GoToParent()`, `GoToChild(int)`, `GoToColumnRow(int, int)`, `GoToSelection()` | Move the current cell pointer through the hierarchy |
| **Query** | `HasSelection()`, `HasParent()`, `NumChildren()`, `NumColumnsRows()`, `SelectionBox()` | Inspect document state |
| **Text Operations** | `GetText()`, `SetText(string_view)`, `IsTextFiltered()`, `SetTextFiltered(bool)` | Read/write cell text content |
| **Grid Operations** | `CreateGrid(int, int)`, `InsertColumn(int)`, `InsertRow(int)`, `Delete(int, int, int, int)` | Modify grid structure |
| **Styling** | `SetBackgroundColor(uint32_t)`, `SetTextColor(uint32_t)`, `SetBorderColor(uint32_t)`, `SetRelativeSize(int)`, `SetStyle(int)`, `GetRelativeSize()`, `GetStyle()` | Apply visual formatting |
| **Column Width** | `GetColWidth()`, `SetColWidth(int)` | Control column dimensions |
| **UI Integration** | `SetStatusMessage(string_view)`, `SetWindowSize(int, int)`, `GetFileNameFromUser(bool)` | Interact with application UI |
| **Metadata** | `GetFileName()`, `GetLastEdit()`, `IsTag()`, `HasImage()`, `SetImage(string_view)` | Access document and cell metadata |
| **Document Management** | `LoadDocument(const char*)` | Load TreeSheets files |

Sources: [src/script_interface.h:6-48]()

## TreeSheetsScriptImpl Implementation

### Core State

`TreeSheetsScriptImpl` maintains three key pointers [src/treesheets_impl.h:1-4] that track the script's context:

Title: Script Implementation State Model
```mermaid
graph TB
    TSImpl["TreeSheetsScriptImpl"]
    
    subgraph State["Member Variables"]
        Doc["document: Document*"]
        Curr["current: Cell*"]
        LCA["lowestcommonancestor: Cell*"]
    end
    
    TSImpl --> State
    
    Doc -.->|"SwitchToCurrentDocument()"| SysFrame["sys->frame->GetCurrentTab()->doc"]
    Curr -.->|"initialized to"| DocRoot["document->root"]
    Curr -.->|"modified by"| NavOps["GoToChild()<br/>GoToParent()<br/>GoToColumnRow()"]
    LCA -.->|"updated by"| UndoOps["AddUndoIfNecessary()"]
```

- **`document: Document*`** [src/treesheets_impl.h:2](): Points to the currently active document obtained from `sys->frame->GetCurrentTab()->doc.get()` [src/treesheets_impl.h:9]() during `SwitchToCurrentDocument()`.
- **`current: Cell*`** [src/treesheets_impl.h:3](): The cell that all operations target; initialized to `document->root.get()` [src/treesheets_impl.h:10]() and modified by navigation commands.
- **`lowestcommonancestor: Cell*`** [src/treesheets_impl.h:4](): Tracks the highest modified cell for undo optimization; managed by `AddUndoIfNecessary()` [src/treesheets_impl.h:14-28]().

Sources: [src/treesheets_impl.h:1-5](), [src/treesheets_impl.h:8-12]()

### Initialization and Lifecycle

The script execution lifecycle follows this sequence:

Title: Script Execution Lifecycle
```mermaid
sequenceDiagram
    participant Script as Lobster Script
    participant SI as ScriptInterface
    participant TS as TreeSheetsScriptImpl
    participant Doc as Document
    
    Script->>SI: Begin Execution
    SI->>TS: ScriptRun(filename)
    TS->>TS: SwitchToCurrentDocument()
    Note over TS: document = current tab's doc<br/>current = document->root<br/>lowestcommonancestor = nullptr
    
    loop Script Operations
        Script->>SI: ts.* function call
        SI->>TS: Operation (e.g., SetText)
        TS->>TS: AddUndoIfNecessary()
        TS->>Doc: Modify cell hierarchy
    end
    
    TS->>Doc: root->ResetChildren()
    TS->>Doc: canvas->Refresh()
    TS->>TS: Clear state pointers
    SI->>Script: Return error message (or empty)
```

Key methods:

- **`SwitchToCurrentDocument()`** [src/treesheets_impl.h:8-12](): Initializes script context by setting `document` to the active tab's document and `current` to the document root.
- **`ScriptRun()`** [src/treesheets_impl.h:36-54](): Entry point that initializes state, executes the Lobster script via `RunLobster` [src/treesheets_impl.h:44](), refreshes the UI via `document->canvas->Refresh()` [src/treesheets_impl.h:48](), and cleans up pointers [src/treesheets_impl.h:50-51]().

Sources: [src/treesheets_impl.h:8-54]()

### Current Cell Navigation Model

Scripts navigate the document hierarchy by modifying the `current` pointer. The navigation model treats the document as a tree of cells:

Title: Navigation Pointers and Target Entities
```mermaid
graph TB
    Root["Root Cell<br/>(document->root)"]
    View["View Cell<br/>(document->currentdrawroot)"]
    Sel["Selected Cell<br/>(document->selected.GetFirst())"]
    Parent["Parent Cell<br/>(current->parent)"]
    Child0["Child 0<br/>(grid->cells[0])"]
    ChildN["Child N<br/>(grid->cells[n])"]
    ColRow["Cell at (x,y)<br/>(grid->C(x,y))"]
    
    Root -.->|"GoToRoot()"| Current["current: Cell*"]
    View -.->|"GoToView()"| Current
    Sel -.->|"GoToSelection()"| Current
    Parent -.->|"GoToParent()"| Current
    Child0 -.->|"GoToChild(0)"| Current
    ChildN -.->|"GoToChild(n)"| Current
    ColRow -.->|"GoToColumnRow(x,y)"| Current
    
    style Current stroke-width:3px
```

**Navigation Methods**:

| Method | Implementation | Notes |
|--------|---------------|-------|
| `GoToRoot()` | `current = document->root.get()` | Always valid [src/treesheets_impl.h:64]() |
| `GoToView()` | `current = document->currentdrawroot` | User's zoomed view [src/treesheets_impl.h:65]() |
| `GoToSelection()` | `current = document->selected.GetFirst()` | Requires `HasSelection()` check [src/treesheets_impl.h:67-70]() |
| `GoToParent()` | `current = current->parent` | Requires `HasParent()` check [src/treesheets_impl.h:72-74]() |
| `GoToChild(n)` | `current = current->grid->cells[n].get()` | Bounds-checked against `xs * ys` [src/treesheets_impl.h:95-99]() |
| `GoToColumnRow(x, y)` | `current = current->grid->C(x, y).get()` | Bounds-checked against grid dimensions [src/treesheets_impl.h:101-105]() |

Sources: [src/treesheets_impl.h:64-105]()

### Undo Management System

`TreeSheetsScriptImpl` implements an optimization to avoid creating redundant undo entries when a script modifies multiple cells:

Title: Script Undo Optimization Flow
```mermaid
flowchart TD
    Start["Script calls SetText/SetStyle/etc"]
    CheckLCA{{"lowestcommonancestor<br/>== nullptr?"}}
    UpdateLCA["UpdateLowestCommonAncestor(true)<br/>Create new undo generation"]
    IsDescendant{{"Is current a descendant<br/>of lowestcommonancestor?"}}
    Return["Return (already covered by undo)"]
    UpdateExisting["UpdateLowestCommonAncestor(false)<br/>Add to existing undo"]
    
    Start --> CheckLCA
    CheckLCA -->|Yes| UpdateLCA
    CheckLCA -->|No| IsDescendant
    IsDescendant -->|Yes| Return
    IsDescendant -->|No| UpdateExisting
    
    UpdateLCA --> End["Proceed with operation"]
    Return --> End
    UpdateExisting --> End
```

**Key Logic** [src/treesheets_impl.h:14-34]():

1. **First Modification**: When `lowestcommonancestor` is `nullptr`, call `UpdateLowestCommonAncestor(true)` to create a new undo generation [src/treesheets_impl.h:15-16]().
2. **Subsequent Modifications**: 
   - If `current` is a descendant of `lowestcommonancestor`, the undo already covers it (return early) [src/treesheets_impl.h:18-25]().
   - Otherwise, update `lowestcommonancestor` to a common ancestor [src/treesheets_impl.h:26]().
3. **Ancestor Selection**: Uses `current->parent` as the lowest common ancestor to cover sibling modifications efficiently [src/treesheets_impl.h:32](). The actual undo is added via `document->AddUndo(lowestcommonancestor, newgeneration)` [src/treesheets_impl.h:33]().

This prevents scripts that modify many cells from creating thousands of undo entries.

Sources: [src/treesheets_impl.h:14-34]()

### Text and Grid Operations

Text operations validate that the `current` cell has a parent before allowing modifications:

```cpp
void SetText(std::string_view t) {
    if (current->parent != nullptr) {
        AddUndoIfNecessary();
        current->text.t = wxString::FromUTF8(t.data(), t.size());
    }
}
```
[src/treesheets_impl.h:111-116]()

Grid operations impose safety limits:

| Operation | Safety Check | Implementation |
|-----------|-------------|----------------|
| `CreateGrid(x, y)` | `x * y < max_new_grid_cells` (256*256) | [src/treesheets_impl.h:125-130]() |
| `InsertColumn(x)` | `x >= 0 && x <= current->grid->xs` | [src/treesheets_impl.h:132-137]() |
| `InsertRow(y)` | `y >= 0 && y <= current->grid->ys` | [src/treesheets_impl.h:139-144]() |
| `Delete(x, y, xs, ys)` | Full bounds validation | [src/treesheets_impl.h:146-155]() |

Sources: [src/treesheets_impl.h:111-155]()

### Style and Color Operations

Style operations directly manipulate cell and grid properties:

Title: Style Property Mapping
```mermaid
graph LR
    SetBG["SetBackgroundColor(uint)"]
    SetTxt["SetTextColor(uint)"]
    SetBorder["SetBorderColor(uint)"]
    SetSize["SetRelativeSize(int)"]
    SetStyle["SetStyle(int)"]
    
    SetBG -->|"current->cellcolor = color"| Cell["Cell Properties"]
    SetTxt -->|"current->textcolor = color"| Cell
    SetSize -->|"current->text.relsize = -relsize"| Text["Text Properties"]
    SetStyle -->|"current->text.stylebits = stylebits"| Text
    SetBorder -->|"current->grid->bordercolor = color"| Grid["Grid Properties"]
```

**Style Bits Encoding** [src/treesheets_impl.h:190-195]():
- Bold: 1
- Italic: 2
- Fixed: 4
- Underline: 8
- Strikethrough: 16

**Relative Size** [src/treesheets_impl.h:183-188](): Stored as negative value internally (e.g., -1 means smaller, 0 means normal, 1 means larger).

Sources: [src/treesheets_impl.h:157-195]()

## Integration with Lobster Native Functions

Native functions in `lobster_impl.cpp` access `TreeSheetsScriptImpl` through a global `ScriptInterface* si` pointer [src/lobster_impl.cpp:11](), establishing the bridge between Lobster's execution environment and TreeSheets operations.

### Registration and Execution Flow

Title: Lobster-to-C++ Dispatch
```mermaid
sequenceDiagram
    participant LS as "Lobster Script"
    participant NFR as "NativeRegistry"
    participant SI as "si: ScriptInterface*"
    participant TS as "TreeSheetsScriptImpl"
    
    Note over NFR: Registration Phase
    NFR->>NFR: "nfr('goto_root', ...)"
    NFR->>NFR: "nfr('set_text', ...)"
    NFR->>NFR: "nfr('create_grid', ...)"
    
    Note over LS: Execution Phase
    LS->>NFR: "ts.set_text('Hello')"
    NFR->>SI: "si->SetText('Hello')"
    SI->>TS: "SetText implementation"
    TS->>TS: "AddUndoIfNecessary()"
    TS-->>LS: "Return"
```

Sources: [src/lobster_impl.cpp:13-215]()

### Native Function Registration Pattern

Each Lobster-callable function in the `ts.*` namespace is registered via the `nfr()` call [src/lobster_impl.cpp:13-215]():

```cpp
nfr("set_text", "text", "S", "", "sets the text of the current cell",
    [](StackPtr &, VM &, Value s) {
        si->SetText(s.sval()->strv());
        return NilVal();
    });
```
[src/lobster_impl.cpp:82-86]()

**Registration Components**:
1. Function name (`"set_text"`) - exposed as `ts.set_text()` in scripts [src/lobster_impl.cpp:82]()
2. Parameter names (`"text"`) - for documentation [src/lobster_impl.cpp:82]()
3. Type signature (`"S"` = string parameter, `""` = void return) [src/lobster_impl.cpp:82]()
4. Documentation string [src/lobster_impl.cpp:82]()
5. Lambda implementation that extracts Lobster values and invokes `ScriptInterface` methods [src/lobster_impl.cpp:83-86]()

**Lobster-to-ScriptInterface Mapping** (selected examples):

| Lobster Function | ScriptInterface Method | Implementation Site |
|-----------------|------------------------|---------------------|
| `ts.goto_root()` | `si->GoToRoot()` | [src/lobster_impl.cpp:14-20]() |
| `ts.goto_view()` | `si->GoToView()` | [src/lobster_impl.cpp:22-26]() |
| `ts.has_selection()` | `si->HasSelection()` | [src/lobster_impl.cpp:28-29]() |
| `ts.goto_selection()` | `si->GoToSelection()` | [src/lobster_impl.cpp:31-36]() |
| `ts.get_text()` | `si->GetText()` | [src/lobster_impl.cpp:76-77]() |
| `ts.set_text(text)` | `si->SetText(text)` | [src/lobster_impl.cpp:82-86]() |
| `ts.create_grid(cols,rows)` | `si->CreateGrid(cols,rows)` | [src/lobster_impl.cpp:94-99]() |
| `ts.set_background_color(color)` | `si->SetBackgroundColor(color)` | [src/lobster_impl.cpp:122-126]() |
| `ts.load_document(filename)` | `si->LoadDocument(filename)` | [src/lobster_impl.cpp:185-189]() |

Complete function list available in [7.3 Script API Reference]().

## Type Definitions and Utilities

The script interface uses simple type aliases for geometric data:

```cpp
using icoord = std::pair<int, int>;
using ibox = std::pair<icoord, icoord>;
```
[src/script_interface.h:3-4]()

**Selection Box Representation** [src/treesheets_impl.h:89-93]():

```cpp
ibox SelectionBox() {
    auto &selection = document->selected;
    return selection.grid ? ibox(icoord(selection.x, selection.y), icoord(selection.xs, selection.ys))
                      : ibox(icoord(0, 0), icoord(0, 0));
}
```

Returns the selection as `((x, y), (width, height))`, or zeroes if no selection exists.

Sources: [src/script_interface.h:3-4](), [src/treesheets_impl.h:89-93]()

## Document Loading and UI Integration

### LoadDocument Implementation

The `LoadDocument()` method [src/treesheets_impl.h:56-62]() enables scripts to open additional TreeSheets files:

```cpp
bool LoadDocument(const char *filename) override {
    auto message = sys->LoadDB(filename);
    if (message.IsEmpty()) { return false; }

    SwitchToCurrentDocument();
    return true;
}
```

After successful loading via `sys->LoadDB` [src/treesheets_impl.h:57](), `SwitchToCurrentDocument()` [src/treesheets_impl.h:60]() resets the script's `document`, `current`, and `lowestcommonancestor` pointers to reference the newly loaded document.

### UI Interaction

Scripts can interact with the TreeSheets frame for basic UI tasks:
- **`SetStatusMessage`**: Updates the application status bar via `sys->frame->SetStatus(ws)` [src/treesheets_impl.h:202-205]().
- **`SetWindowSize`**: Resizes the main application window via `sys->frame->SetSize(width, height)` [src/treesheets_impl.h:207]().
- **`GetFileNameFromUser`**: Displays a native file selector dialog using `wxFileDialog` flags [src/treesheets_impl.h:209-214]().

Sources: [src/treesheets_impl.h:56-62](), [src/treesheets_impl.h:202-214]()

## Safety Limits and Validation

The implementation enforces several safety constraints:

| Limit | Value | Purpose |
|-------|-------|---------|
| `max_new_grid_cells` | 256 × 256 = 65,536 | Prevent memory exhaustion from scripts creating massive grids [src/treesheets_impl.h:6]() |
| Relative size clamp | [-10, 10] | Prevent extreme text scaling [src/lobster_impl.cpp:155]() |
| Bounds checking | All grid operations | Prevent out-of-bounds access in grid manipulation [src/treesheets_impl.h:133, 140, 147]() |
| Parent validation | Text modifications | Prevent modification of root cell text [src/treesheets_impl.h:112]() |

Sources: [src/treesheets_impl.h:6, 112, 133, 140, 147](), [src/lobster_impl.cpp:155]()

---

# Page: Script API Reference

# Script API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/script_reference.html
- [TS/scripts/Export JSON.lobster](TS/scripts/Export JSON.lobster)
- TS/scripts/Statistics.lobster
- src/lobster_impl.cpp
- src/script_interface.h
- src/treesheets_impl.h

</details>



## Purpose and Scope

This document provides a comprehensive reference for all TreeSheets scripting API functions available in the `ts` namespace. These functions enable Lobster scripts to programmatically read and manipulate TreeSheets documents. For information about Lobster integration and VM setup, see [7.1 Lobster Integration](). For details on the underlying interface implementation and undo tracking, see [7.2 Script Interface]().

All functions operate on a **current cell** pointer that is maintained throughout script execution within the `TreeSheetsScriptImpl` class. This pointer starts at the document root and can be navigated through the cell hierarchy using navigation functions.

**Sources:** [src/treesheets_impl.h:1-54](), [src/lobster_impl.cpp:9-13]()

---

## API Architecture

The following diagram shows how script functions map from the Lobster runtime to the C++ implementation layers:

**Script API Bridge**
```mermaid
graph TD
    subgraph "Lobster Script Space"
        Script["User Script<br/>TS/scripts/*.lobster"]
    end
    
    subgraph "Native Function Registry (lobster_impl.cpp)"
        NFR["NativeRegistry<br/>ts namespace<br/>nfr() registrations"]
    end
    
    subgraph "Script Interface Layer (script_interface.h)"
        SI["ScriptInterface<br/>Abstract Virtual API"]
        TSSI["TreeSheetsScriptImpl<br/>current: Cell*<br/>document: Document*"]
    end
    
    subgraph "Data Model Space"
        Doc["Document<br/>root, selected"]
        Cell["Cell<br/>text, grid, parent"]
        Grid["Grid<br/>cells, xs, ys"]
    end
    
    Script -->|"ts.goto_child(n)"| NFR
    NFR -->|"si->GoToChild(n)"| SI
    SI -.implements.-> TSSI
    TSSI -->|"current = current->grid->cells[n]"| Cell
    TSSI -->|"AddUndoIfNecessary()"| Doc
    Cell --> Grid
    Grid --> Cell
```

**Sources:** [src/lobster_impl.cpp:13-196](), [src/treesheets_impl.h:1-35](), [src/script_interface.h:6-48]()

---

## Current Cell Navigation Model

All script operations work relative to a **current cell** pointer. The following diagram illustrates the navigation model within the document hierarchy:

**Navigation State Transitions**
```mermaid
graph TB
    Root["Document Root<br/>(initial current cell)"]
    
    View["Current View<br/>(zoomed cell)"]
    
    Selection["Selection<br/>(first selected cell)"]
    
    Parent["Parent Cell<br/>GoToParent()"]
    
    Current["Current Cell Pointer<br/>(Internal State)"]
    
    ChildN["Child N<br/>GoToChild(n)"]
    
    ColRow["Cell at (x,y)<br/>GoToColumnRow(x,y)"]
    
    Root -->|"ts.goto_root()"| Current
    View -->|"ts.goto_view()"| Current
    Selection -->|"ts.goto_selection()"| Current
    Parent <-->|"ts.goto_parent() / ts.goto_child()"| Current
    Current -->|"ts.goto_child(n)"| ChildN
    Current -->|"ts.goto_column_row(x,y)"| ColRow
```

**Sources:** [src/treesheets_impl.h:63-105](), [src/lobster_impl.cpp:14-74]()

---

## Navigation Functions

Functions for moving the current cell pointer through the document hierarchy.

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `ts.goto_root()` | - | - | Sets current cell to document root (default at script start) |
| `ts.goto_view()` | - | - | Sets current cell to the user's current zoom level |
| `ts.goto_selection()` | - | - | Sets current cell to first cell in selection (if any) |
| `ts.goto_parent()` | - | - | Sets current cell to parent of current cell |
| `ts.goto_child(n)` | `n: int` | - | Sets current cell to nth child (linear index) |
| `ts.goto_column_row(col, row)` | `col: int, row: int` | - | Sets current cell to child at column/row position |

**Implementation Details:**
- `GoToChild(n)` uses linear indexing: `current = current->grid->cells[n].get()` [src/treesheets_impl.h:95-99]()
- `GoToColumnRow(x, y)` uses grid indexing: `current = current->grid->C(x, y).get()` [src/treesheets_impl.h:101-105]()
- Navigation is bounds-checked; invalid indices are ignored.
- `GoToSelection()` uses `document->selected.GetFirst()` [src/treesheets_impl.h:67-70]()

**Sources:** [src/treesheets_impl.h:63-105](), [src/lobster_impl.cpp:14-74]()

---

## Query Functions

Functions for inspecting the current cell and document state.

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `ts.has_selection()` | - | `int` (bool) | Whether a selection exists in the document |
| `ts.has_parent()` | - | `int` (bool) | Whether current cell has a parent (false for root) |
| `ts.num_children()` | - | `int` | Total number of children (rows × columns), 0 if no grid |
| `ts.num_columns_rows()` | - | `int2` | Number of columns and rows as `(xs, ys)` |
| `ts.selection()` | - | `int2, int2` | Selection size `(xs, ys)` and position `(x, y)`, or zeroes if none |
| `ts.is_tag()` | - | `int` (bool) | Whether the current cell is considered a tag |
| `ts.has_image()` | - | `int` (bool) | Whether the current cell contains an image |

**Return Value Notes:**
- Lobster uses `int` for boolean values: 0 = false, non-zero = true [src/lobster_impl.cpp:29]().
- `num_children()` returns `xs * ys` from the current cell's grid [src/treesheets_impl.h:75-76]().
- `selection()` returns two `int2` vectors (4 total values) representing the selection box [src/lobster_impl.cpp:56-62]().

**Sources:** [src/treesheets_impl.h:66-93](), [src/script_interface.h:43-44](), [src/lobster_impl.cpp:28-63]()

---

## Content Access Functions

Functions for reading and modifying cell text and notes.

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `ts.get_text()` | - | `string` | Text content of current cell |
| `ts.get_note()` | - | `string` | Note content of current cell |
| `ts.set_text(text)` | `text: string` | - | Sets text of current cell (triggers undo) |
| `ts.set_note(text)` | `text: string` | - | Sets note of current cell (triggers undo) |

**Implementation Details:**
- Text is stored as `wxString` internally and converted to/from UTF-8 for scripting [src/treesheets_impl.h:107-123]().
- `SetText()` and `SetNote()` call `AddUndoIfNecessary()` before modification [src/treesheets_impl.h:113,120]().
- Setting text/note on root cell is ignored (requires `current->parent != nullptr` check) [src/treesheets_impl.h:112,119]().

**Sources:** [src/treesheets_impl.h:107-123](), [src/lobster_impl.cpp:76-92]()

---

## Grid Structure Operations

Functions for creating and modifying grid structures within cells.

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `ts.create_grid(cols, rows)` | `cols: int, rows: int` | - | Creates grid in current cell if none exists |
| `ts.insert_column(c)` | `c: int` | - | Inserts column before column `c` |
| `ts.insert_row(r)` | `r: int` | - | Inserts row before row `r` |
| `ts.delete(position, size)` | `position: int2, size: int2` | - | Deletes cells in rectangle; removes empty columns/rows |
| `ts.get_col_width()` | - | `int` | Gets the column width of the current cell |
| `ts.set_col_width(w)` | `w: int` | - | Sets the column width of the current cell |

**Constraints:**
- `create_grid()` has a maximum of `256 × 256 = 65,536` cells (`max_new_grid_cells`) [src/treesheets_impl.h:6,126]().
- `insert_column(c)` requires `c >= 0 && c <= current->grid->xs` [src/treesheets_impl.h:133]().
- `delete()` validates rectangle bounds before calling `MultiCellDeleteSub` [src/treesheets_impl.h:146-155]().

**Sources:** [src/treesheets_impl.h:6-155](), [src/treesheets_impl.h:81-87](), [src/lobster_impl.cpp:94-120]()

---

## Styling Functions

### Color and Text Styling

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `ts.set_background_color(color)` | `color: float4` | - | Sets cell background color |
| `ts.set_text_color(color)` | `color: float4` | - | Sets cell text color |
| `ts.set_border_color(color)` | `color: float4` | - | Sets grid border color |
| `ts.get_relative_size()` | - | `int` | Returns relative text size (0 = normal) |
| `ts.set_relative_size(size)` | `size: int` | - | Sets relative size; clamped to `[-10, 10]` |
| `ts.get_style_bits()` | - | `int` | Returns style bitfield |
| `ts.set_style_bits(stylebits)` | `stylebits: int` | - | Sets style bitfield |
| `ts.set_text_filtered(filtered)`| `filtered: bool`| - | Sets whether the text is filtered |
| `ts.is_text_filtered()` | - | `int` (bool) | Whether the text is filtered |

**Style Bits:**
- `BOLD = 1`, `ITALIC = 2`, `FIXED = 4`, `UNDERLINE = 8`, `STRIKETHRU = 16` [src/lobster_impl.cpp:160-161]().

**Sources:** [src/treesheets_impl.h:157-195](), [src/lobster_impl.cpp:122-169]()

---

## Document and Utility Operations

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `ts.load_document(filename)` | `filename: string` | `int` (bool) | Loads document and makes it active |
| `ts.get_filename()` | - | `string` | Returns current document's filename |
| `ts.get_filename_from_user(is_save)` | `is_save: int` | `string` | Shows file dialog; returns filename |
| `ts.set_status_message(msg)` | `msg: string` | - | Displays message in status bar |
| `ts.get_last_edit()` | - | `int` | Timestamp of last edit to current cell |
| `ts.set_window_size(w, h)` | `w: int, h: int` | - | Resizes the application window |
| `ts.set_image(filename)` | `filename: string` | `int` (bool) | Loads an image into the current cell |
| `ts.remove_image()` | - | - | Removes the image from the current cell |

**Sources:** [src/treesheets_impl.h:56-62](), [src/treesheets_impl.h:197-207](), [src/script_interface.h:38-46](), [src/lobster_impl.cpp:170-195]()

---

## Example Scripts

### Statistics.lobster
This script demonstrates document recursion to count cells and characters within a selection.
[TS/scripts/Statistics.lobster:1-28]()

```lobster
import std
var cells = 0
var chars = 0

def count_cell() -> void:
    cells++
    chars += ts.get_text().length
    for(ts.num_children()) i:
        ts.goto_child(i)
        count_cell()
        ts.goto_parent()

ts.goto_selection()
let size, start = ts.selection()
ts.goto_parent()
let g = ts.num_columns_rows()
for(ts.num_children()) j:
    if j % g[0] >= start[0] and j % g[0] < start[0] + size[0] and j / g[0] >= start[1] and j / g[0] < start[1] + size[1]:
        ts.goto_child(j)
        count_cell()
        ts.goto_parent()
ts.set_status_message("Selection contains {cells} cell(s) with {chars} character(s)")
```

### Export JSON.lobster
Demonstrates using navigation and text access to export the document structure to a JSON-formatted file using recursion and string escaping.
[TS/scripts/Export JSON.lobster:1-49]()

---

## Undo System Integration

The scripting API automatically integrates with the TreeSheets undo system via `AddUndoIfNecessary()`.

**Undo Flow**
```mermaid
graph TD
    Op["Mutation Operation<br/>(e.g. SetText)"]
    AU["AddUndoIfNecessary()"]
    Check{"Has LCA?"}
    ULCA["UpdateLowestCommonAncestor()"]
    DocUndo["document->AddUndo(lca)"]
    
    Op --> AU
    AU --> Check
    Check -->|No| ULCA
    Check -->|Yes| Chain{"Current in chain?"}
    Chain -->|No| ULCA
    ULCA --> DocUndo
```

**Implementation:**
- `AddUndoIfNecessary()` tracks the `lowestcommonancestor` to avoid redundant undo states during script execution [src/treesheets_impl.h:14-28]().
- `UpdateLowestCommonAncestor()` sets the parent of the current cell as the undo point [src/treesheets_impl.h:30-34]().

**Sources:** [src/treesheets_impl.h:14-34]()

---

# Page: File Format and Persistence

# File Format and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- TS/docs/file_format_spec.txt
- TS/docs/history.txt
- TS/docs/screenshots.html
- TS/docs/tutorial.html
- TS/readme-zh_CN.html
- ZLIB_LICENSE.txt
- src/document.h
- src/main.cpp
- src/system.h

</details>



This document describes TreeSheets' native `.cts` file format, the serialization/deserialization process for the hierarchical cell-grid data model, and the import/export capabilities for interoperating with other formats. For information about the in-memory data structures being persisted, see [Grid and Cell Architecture](#3.1). For details about the document lifecycle and file operations, see [Document Management](#2.2).

---

## Native .cts File Format

TreeSheets uses a custom binary format with the `.cts` extension. The format is designed for efficient storage of hierarchical spreadsheet data with embedded images, compression, and version compatibility.

### File Header Structure

The `.cts` file begins with a fixed header that identifies the file type and version:

```mermaid
graph LR
    FileStart["File Start"] --> Magic["Magic: 'TSFF'<br/>(4 bytes)"]
    Magic --> Version["Version byte<br/>(1 byte)"]
    Version --> SelInfo["Selection Info<br/>(xs, ys, zoom)"]
    SelInfo --> ImageSection["Image Section<br/>(variable)"]
    ImageSection --> DataMarker["Data Marker: 'D'<br/>(1 byte)"]
    DataMarker --> CompressedData["Zlib Compressed<br/>Cell Tree Data"]
```

**Sources:** [src/document.h:168-187](), [TS/docs/file_format_spec.txt:3-17]()

### Version Management

TreeSheets tracks format versions using the `TS_VERSION` constant, which is currently defined as 25 [src/main.cpp:3](). Version compatibility is enforced during file loading:

| Version Check | Behavior |
|---------------|----------|
| File version > `TS_VERSION` | Load rejected with error |
| File version ≤ `TS_VERSION` | Load successful with backward compatibility |
| `sys->versionlastloaded` | Stores loaded file version for conditional parsing [src/system.h:20]() |

The version byte enables progressive enhancement of the format while maintaining backward compatibility. Different code paths handle features introduced in specific versions, such as the addition of tags or image scaling.

**Sources:** [src/main.cpp:3](), [src/document.h:169](), [src/system.h:20](), [TS/docs/file_format_spec.txt:6]()

### Binary Layout

The complete file structure follows this sequence:

```mermaid
graph TD
    Header["TSFF Header Block"]
    Header --> Version["Version: 1 byte"]
    Version --> Selection["Selection Data<br/>xs: 1 byte<br/>ys: 1 byte<br/>zoom: 1 byte"]
    Selection --> ImageLoop{"More Images?"}
    
    ImageLoop -->|Yes| ImageType["Image Type<br/>'I' = PNG<br/>'J' = JPEG"]
    ImageType --> ImageScale["Display Scale<br/>(8 bytes double)"]
    ImageScale --> ImageLen["Image Length<br/>(8 bytes int64)"]
    ImageLen --> ImageData["Image Data<br/>(raw bytes)"]
    ImageData --> ImageLoop
    
    ImageLoop -->|No| DataMarker["'D' marker"]
    DataMarker --> Zlib["Zlib Compression Stream"]
    Zlib --> CellTree["Recursive Cell Tree<br/>(Grid → Cell → Text)"]
    CellTree --> Tags["Tag Definitions<br/>(name → color)"]
    Tags --> EOF["End of File"]
```

**Sources:** [src/document.h:168-197](), [TS/docs/file_format_spec.txt:3-23]()

For details on the header and zlib structure, see [Native Format (.cts)](#8.1).

---

## Serialization Process

The save operation traverses the document's cell-grid tree recursively, writing each component's state to a `wxDataOutputStream` wrapped in zlib compression.

### Save Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Document
    participant wxDataOutputStream
    participant ZlibStream
    participant Cell
    participant Grid
    participant Text
    participant FileSystem
    
    User->>Document: SaveDB()
    Document->>Document: Write header: "TSFF" + version
    Document->>wxDataOutputStream: Write selection (xs, ys, zoom)
    Document->>Document: RefreshImageRefCount(true)
    
    loop For each referenced image
        Document->>wxDataOutputStream: Write image type
        Document->>wxDataOutputStream: Write display_scale
        Document->>wxDataOutputStream: Write image data length
        Document->>wxDataOutputStream: Write raw image data
    end
    
    Document->>wxDataOutputStream: Write 'D' marker
    Document->>ZlibStream: Initialize (compression level 9)
    Document->>Cell: root->Save(dos, ocs)
    Cell->>wxDataOutputStream: Write celltype, colors, drawstyle
    Cell->>Text: text.Save(dos)
    Text->>wxDataOutputStream: Write text, relsize, image index, stylebits
    Cell->>Grid: grid->Save(dos, ocs)
    Grid->>wxDataOutputStream: Write xs, ys, bordercolor, spacing
    
    loop For each cell in grid
        Grid->>Cell: Recursive Save()
    end
    
    loop For each tag
        Document->>wxDataOutputStream: Write tag name and color
    end
    
    Document->>wxDataOutputStream: Write empty string (terminator)
    ZlibStream->>FileSystem: Flush compressed data
    Document->>Document: Mark as unmodified
```

**Key save methods:**
- `Document::SaveDB()` - orchestrates the entire save process [src/document.h:136-198]()
- `Cell::Save()` - writes cell metadata and delegates to text/grid [src/document.h:191](), [TS/docs/file_format_spec.txt:34-49]()
- `Grid::Save()` - writes grid dimensions and recursively saves cells [TS/docs/file_format_spec.txt:50-59]()

**Sources:** [src/document.h:136-198](), [TS/docs/file_format_spec.txt:34-60]()

### Data Type Encoding

TreeSheets uses `wxDataOutputStream` for platform-independent binary serialization:

| Data Type | Method | Size |
|-----------|--------|------|
| Strings | `WriteString()` | Length-prefixed UTF-8 [src/document.h:193, 196](), [TS/docs/file_format_spec.txt:62]() |
| 8-bit integers | `Write8()` | 1 byte [src/document.h:171-173]() |
| 32-bit integers | `Write32()` | 4 bytes [src/document.h:194]() |
| 64-bit integers | `Write64()` | 8 bytes [src/document.h:181]() |
| Doubles | `WriteDouble()` | 8 bytes [src/document.h:179]() |

Cell flags use bitmasking to encode multiple states efficiently, specifically combining content types and selection status [TS/docs/file_format_spec.txt:40-41]().

**Sources:** [src/document.h:171-196](), [TS/docs/file_format_spec.txt:40-41, 62]()

For details on recursive serialization and compatibility, see [Serialization and Deserialization](#8.2).

---

## Deserialization Process

Loading reverses the save process, reconstructing the document tree from the binary format with version-specific parsing.

### Load Pipeline

```mermaid
sequenceDiagram
    participant User
    participant System
    participant wxDataInputStream
    participant ZlibStream
    participant Cell
    participant Grid
    participant Text
    participant Document
    
    User->>System: LoadDB(filename)
    System->>wxDataInputStream: Open file stream
    wxDataInputStream->>System: Read 4 bytes
    System->>System: Verify "TSFF" magic
    System->>System: Read versionlastloaded
    System->>System: Check version ≤ TS_VERSION
    System->>System: Read selection (xs, ys, zoom)
    
    loop Until 'D' marker
        System->>wxDataInputStream: Read image type ('I' or 'J')
        System->>wxDataInputStream: Read display_scale
        System->>wxDataInputStream: Read image length
        System->>wxDataInputStream: Read image data
        System->>System: AddImageToList()
    end
    
    System->>ZlibStream: Initialize decompression
    System->>Cell: LoadWhich(dis, nullptr, ...)
    Cell->>wxDataInputStream: Read celltype, colors, drawstyle
    Cell->>wxDataInputStream: Read cell flags
    
    alt Flags & TS_TEXT or TS_BOTH
        Cell->>Text: text.Load(dis)
        Text->>wxDataInputStream: Read text, relsize, image index
    end
    
    alt Flags & TS_GRID or TS_BOTH
        Cell->>Grid: LoadGrid(dis, ...)
        Grid->>wxDataInputStream: Read xs, ys, bordercolor
        loop For each cell in grid
            Grid->>Cell: LoadWhich() recursively
        end
    end
    
    loop Until empty string
        System->>wxDataInputStream: Read tag name
        System->>wxDataInputStream: Read tag color
    end
    
    System->>Document: InitWith(root, filename, ics, xs, ys)
```

**Key load methods:**
- `System::LoadDB()` - coordinates file reading and document creation [src/system.h:124-148]()
- `Cell::LoadWhich()` - static factory method that reads cell type and constructs appropriate cell [TS/docs/file_format_spec.txt:34-36]()
- `Text::Load()` - restores text content and references image list [TS/docs/file_format_spec.txt:42-49]()

**Sources:** [src/system.h:124-148](), [TS/docs/file_format_spec.txt:34-60]()

---

## Image Management and Persistence

TreeSheets handles embedded images with deduplication, reference counting, and efficient storage. The application supports PNG ('I') and JPEG ('J') formats [src/main.cpp:32-33]().

### Image Storage Architecture

```mermaid
graph TB
    subgraph "Document_Cells"
        C1["Cell_1<br/>text.image_index"]
        C2["Cell_2<br/>text.image_index"]
        C3["Cell_3<br/>text.image_index"]
    end
    
    subgraph "System_Image_List"
        IL["System::imagelist"]
        Img1["Image_Object<br/>type: 'I'<br/>trefc: 3<br/>data: [bytes]"]
        Img2["Image_Object<br/>type: 'J'<br/>trefc: 0"]
    end
    
    C1 --> Img1
    C2 --> Img1
    C3 --> Img1
    IL --> Img1
    IL --> Img2
    
    Img1 -.Only_saved_if.-> SaveCondition["trefc > 0"]
    Img2 -.Not_saved.-> SaveCondition
```

**Image properties:**
- `type` - 'I' for PNG, 'J' for JPEG [src/document.h:178](), [TS/docs/file_format_spec.txt:28]()
- `trefc` - temporary reference count (recalculated on save) [src/document.h:177]()
- `display_scale` - scaling factor for display [src/document.h:179](), [TS/docs/file_format_spec.txt:29]()

**Sources:** [src/main.cpp:32-33](), [src/document.h:174-185](), [src/system.h:18](), [TS/docs/file_format_spec.txt:25-32]()

---

## Import and Export

TreeSheets supports multiple file formats for interoperability, including XML, HTML, CSV, and plain text.

### Export Capabilities

The application provides a variety of export options mapped to internal actions:
- **XML/HTML**: Preserves structural hierarchy (e.g., `A_EXPXML`, `A_EXPHTMLT`) [src/main.cpp:54-59](), [TS/docs/tutorial.html:90]().
- **CSV/Text**: Flattens data for spreadsheets or simple text editors (e.g., `A_EXPCSV`, `A_EXPTEXT`) [src/main.cpp:60, 191](), [TS/docs/history.txt:47]().
- **Images**: Renders the document or selection to PNG/JPEG (e.g., `A_SAVE_AS_PNG`, `A_SAVE_AS_JPEG`) [src/main.cpp:234-235](), [TS/docs/history.txt:69]().

For implementation details, see [Import and Export](#8.3).

**Sources:** [src/main.cpp:54-60, 191, 234-235](), [TS/docs/tutorial.html:90](), [TS/docs/history.txt:47, 69]()

---

## Autosave and Backup System

### Autosave Mechanism

The `every_second_timer` triggers periodic checks for modified documents [src/system.h:52-57]().

```mermaid
graph TD
    Timer["System::every_second_timer<br/>(1 second interval)"] --> SaveCheck["System::SaveCheck()"]
    SaveCheck --> LoopDocs["Loop through all open documents"]
    LoopDocs --> AutoSave["Document::AutoSave()"]
    
    AutoSave --> Conditions{"Autosave enabled?<br/>File has name?<br/>Has modifications?"}
    Conditions -->|Yes| TempSave["Document::SaveDB(istempfile=true)"]
```

**Sources:** [src/system.h:31, 52-57](), [src/document.h:37-41, 136-147]()

### Backup File Management

When saving a file, TreeSheets can create a backup of the previous version if configured via `System::makebaks` [src/system.h:29]().

```mermaid
graph TD
    SaveStart["Document::SaveDB(istempfile=false)"] --> CheckBak{"System::makebaks<br/>enabled?"}
    CheckBak -->|Yes| Rename["Rename original to<br/>System::BakName(filename)"]
    Rename --> SaveOriginal["Save to original filename"]
```

**Sources:** [src/system.h:29, 78](), [src/document.h:147-152, 199]()

---

# Page: Native Format (.cts)

# Native Format (.cts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- TS/docs/file_format_spec.txt
- TS/docs/history.txt
- TS/docs/screenshots.html
- TS/docs/tutorial.html
- TS/readme-zh_CN.html
- ZLIB_LICENSE.txt
- src/document.h
- src/main.cpp
- src/system.h

</details>



This document describes the TreeSheets native binary file format (`.cts`), including its structure, serialization process, compression, and version handling. For information about the serialization and deserialization algorithms used within the format, see Serialization and Deserialization. For import/export to other formats, see Import and Export.

## Purpose and Scope

The `.cts` format is TreeSheets' proprietary binary file format designed for efficient storage of hierarchical spreadsheet documents. It stores the complete document state including:

- Cell hierarchy (recursive grid-cell tree structure)
- Text content with rich formatting
- Embedded images with deduplication
- Selection state and zoom level
- User-defined tags with colors
- Grid settings and visual properties

The format uses zlib compression for the document tree and stores images uncompressed for direct access.

## File Format Structure

The `.cts` format consists of a header section, an image section, and a compressed data section.

### High-Level Layout

"TSFF File Structure Overview"
```mermaid
graph TD
    File["TSFF_File_(.cts)"]
    Header["Header_Section"]
    ImageLoop["Image_Section_(Loop)"]
    Marker["Data_Marker_'D'"]
    Compressed["Zlib-Compressed_Data"]
    
    File --> Header
    File --> ImageLoop
    File --> Marker
    File --> Compressed
    
    Header --> Magic["Magic_Bytes:_'TSFF'"]
    Header --> Version["Version_Byte"]
    Header --> SelX["Selection_xs_(8-bit)"]
    Header --> SelY["Selection_ys_(8-bit)"]
    Header --> Zoom["Zoom_Level_(8-bit)"]
    
    ImageLoop --> ImgType["Image_Type_('I'=PNG,_'J'=JPEG)"]
    ImageLoop --> Scale["Display_Scale_(double)"]
    ImageLoop --> Len["Image_Length_(64-bit)"]
    ImageLoop --> Data["Image_Data_(raw_bytes)"]
    ImageLoop --> ImgType
    
    Compressed --> CellTree["Recursive_Cell/Grid_Tree"]
    Compressed --> Tags["Tag_Dictionary"]
    Compressed --> End["Empty_String_Terminator"]
```

**Sources:** [src/document.h:168-197](), [TS/docs/file_format_spec.txt:3-23]()

### Header Section Details

The header is a fixed-size structure at the beginning of every `.cts` file:

| Offset | Size | Type | Field | Description |
|--------|------|------|-------|-------------|
| 0 | 4 | char[4] | magic | Always "TSFF" (TreeSheets File Format) [TS/docs/file_format_spec.txt:5-5]() |
| 4 | 1 | uint8 | version | Format version (defined by `TS_VERSION`) [src/document.h:169-170]() |
| 5 | 1 | uint8 | selected.xs | Selection width [src/document.h:171-171]() |
| 6 | 1 | uint8 | selected.ys | Selection height [src/document.h:172-172]() |
| 7 | 1 | uint8 | zoomlevel | Zoom level (stored as `drawpath.size()`) [src/document.h:173-173]() |

**Sources:** [src/document.h:168-173](), [TS/docs/file_format_spec.txt:5-10]()

### Version History

The format version determines which features are available and how data is interpreted. The `TS_VERSION` is defined globally and checked during loading.

| Version | Changes |
|---------|---------|
| < 21 | No selection state stored (defaults to 1x1) |
| 21+ | Stores selection xs/ys coordinates |
| 22+ | Images stored with 64-bit length field |
| 23+ | Zoom level stored in header [TS/docs/file_format_spec.txt:1-1]() |
| 24+ | Tag colors stored (32-bit) |
| 25 | Current version [src/main.cpp:3-3]() |

**Version Compatibility:** Files with versions newer than the current `TS_VERSION` cannot be loaded. `System::versionlastloaded` tracks the version of the file currently being processed.

**Sources:** [src/document.h:169-170](), [src/system.h:20-20](), [TS/docs/file_format_spec.txt:6-6](), [src/main.cpp:3-3]()

## Image Storage Section

Images are stored sequentially after the header, with each image prefixed by metadata. Images are deduplicated using reference counting during the save process.

### Image Entry Format

"Image Data Layout"
```mermaid
graph LR
    Entry["Image_Entry"]
    Type["Type_Byte"]
    Scale["Display_Scale"]
    Length["Data_Length"]
    Data["Raw_Image_Data"]
    
    Entry --> Type
    Entry --> Scale
    Entry --> Length
    Entry --> Data
    
    Type -->|'I'| PNG["PNG_Format"]
    Type -->|'J'| JPEG["JPEG_Format"]
    
    Scale --> Double["8-byte_double"]
    Length --> Int64["8-byte_uint64"]
    Data --> Bytes["Variable_length_bytes"]
```

**Image Type Mapping:**
TreeSheets supports PNG and JPEG formats as defined in the `imagetypes` map.
- `'I'`: PNG format [src/main.cpp:33-33](), [TS/docs/file_format_spec.txt:28-28]()
- `'J'`: JPEG format [src/main.cpp:33-33](), [TS/docs/file_format_spec.txt:28-28]()

**Sources:** [src/document.h:177-185](), [TS/docs/file_format_spec.txt:25-32](), [src/main.cpp:32-33]()

### Image Deduplication

During save, TreeSheets uses reference counting to avoid storing unused images.

"Image Persistence Sequence"
```mermaid
sequenceDiagram
    participant Save as Document::SaveDB
    participant Refresh as Document::RefreshImageRefCount
    participant ImageList as System::imagelist
    
    Save->>Refresh: RefreshImageRefCount(true)
    
    loop For each image in sys->imagelist
        Save->>ImageList: Check if image.trefc > 0
        alt Image is referenced
            Save->>Save: Write type ('I'/'J')
            Save->>Save: Write display_scale (double)
            Save->>Save: Write data size (64-bit)
            Save->>Save: Write image.data
            Save->>ImageList: Update image.savedindex
        end
    end
```

**Reference Counting:** Only images with `trefc > 0` (referenced by at least one cell) are saved to the file.

**Sources:** [src/document.h:174-185](), [src/system.h:18-18]()

## Compressed Data Section

After the image section, a single byte `'D'` marks the beginning of the compressed data section. This section uses zlib compression (level 9) and contains the document tree and metadata.

### Data Marker and Compression

"Compression Pipeline"
```mermaid
graph TD
    Marker["Marker_Byte_'D'"]
    ZlibStream["wxZlibOutputStream"]
    DataStream["wxDataOutputStream"]
    
    Marker --> ZlibStream
    ZlibStream -->|compression_level_9| DataStream
    
    DataStream --> CellData["root->Save(dos,_ocs)"]
    DataStream --> TagLoop["Tag_Dictionary_Loop"]
    DataStream --> Terminator["Empty_String"]
    
    TagLoop --> TagKey["WriteString(tag)"]
    TagLoop --> TagColor["Write32(color)"]
    TagLoop --> TagLoop
```

**Compression Settings:**
- Algorithm: zlib deflate [src/document.h:188-188]()
- Compression level: 9 (maximum) [src/document.h:188-188]()
- Stream class: `wxZlibOutputStream` [src/document.h:188-188]()

**Sources:** [src/document.h:187-197](), [TS/docs/file_format_spec.txt:14-16]()

### Cell Tree Serialization

The cell tree is serialized recursively through `root->Save(dos, ocs)`, where `ocs` is the currently selected cell. The recursive structure mirrors the document's grid-cell hierarchy.

**Key Parameters:**
- `dos`: `wxDataOutputStream` for writing serialized data [src/document.h:191-191]()
- `ocs`: Pointer to currently selected cell (used to restore selection on load) [src/document.h:138-144]()

The actual serialization format for cells and grids is detailed in Serialization and Deserialization.

**Sources:** [src/document.h:191-191](), [TS/docs/file_format_spec.txt:34-60]()

### Tag Dictionary Format

After the cell tree, user-defined tags are stored as key-value pairs. Each tag is a string followed by a 32-bit color value.

"Tag Persistence Loop"
```mermaid
graph LR
    TagLoop["Tag_Loop"]
    Key["WriteString(tag_name)"]
    Color["Write32(color)"]
    Next["Next_Tag"]
    End["WriteString(empty)"]
    
    TagLoop --> Key
    Key --> Color
    Color --> Next
    Next --> TagLoop
    Next --> End
```

**Termination:** An empty string (`wxEmptyString`) marks the end of the tag dictionary.

**Sources:** [src/document.h:192-196](), [TS/docs/file_format_spec.txt:19-22]()

## Save Process

The save process involves creating a temporary file, writing the header and compressed data, and then performing an atomic rename.

"Document Save Workflow"
```mermaid
sequenceDiagram
    participant Doc as Document
    participant SaveDB as Document::SaveDB
    participant File as wxFFileOutputStream
    participant Backup as System::BakName
    
    Doc->>SaveDB: Save request
    
    Note over SaveDB: Determine target filenames
    
    SaveDB->>File: Open file for writing
    SaveDB->>File: Write "TSFF" magic
    SaveDB->>File: Write version byte
    SaveDB->>File: Write selection xs/ys
    SaveDB->>File: Write zoom level
    
    SaveDB->>Doc: RefreshImageRefCount(true)
    
    loop For each referenced image
        SaveDB->>File: Write image metadata and data
    end
    
    SaveDB->>File: Write 'D' marker
    SaveDB->>File: Initialize wxZlibOutputStream(9)
    SaveDB->>Doc: root->Save(dos, ocs)
    
    loop For each tag in tags
        SaveDB->>File: Write tag name and color
    end
    
    SaveDB->>File: Write empty string terminator
    
    opt Backup enabled (sys->makebaks)
        SaveDB->>Backup: Rename existing file to .bak
    end
```

**Sources:** [src/document.h:136-200](), [src/system.h:29-29]()

### Backup and Autosave

TreeSheets maintains two types of backup files:

1. **Manual Backup (`.bak`):** Created before each manual save if `sys->makebaks` is enabled [src/document.h:199-200]().
2. **Autosave:** Managed by `System::every_second_timer` which triggers `SaveCheck` [src/system.h:52-57]().

**Sources:** [src/system.h:29-31, 52-57](), [src/document.h:199-200]()

## File Operations API

### Document Class Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `SaveDB(bool *success, bool istempfile, int page)` | Serializes document to `.cts` format [src/document.h:136-136]() | `wxString` (status message) |
| `ChangeFileName(const wxString &newfilename, bool checkext)` | Updates document filename and ensures `.cts` extension [src/document.h:127-127]() | `void` |

**Sources:** [src/document.h:127-134, 136-197]()

### System Class Properties

| Property | Role in Persistence |
|--------|---------|
| `imagelist` | Global list of images for deduplication [src/system.h:18-18]() |
| `versionlastloaded` | Tracks the version of the last opened file [src/system.h:20-20]() |
| `makebaks` | Boolean flag for creating `.bak` files [src/system.h:29-29]() |

**Sources:** [src/system.h:18-29]()

---

# Page: Serialization and Deserialization

# Serialization and Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/main.cpp
- src/system.h
- src/text.h

</details>



## Purpose and Scope

This page documents the serialization and deserialization mechanisms used to persist TreeSheets documents to disk and load them back into memory. TreeSheets uses a custom binary file format (`.cts`) with zlib compression to store hierarchical cell-grid structures efficiently.

For information about the in-memory data model being serialized, see Grid and Cell Architecture. For details on the native file format structure, see Native Format (.cts). For import/export to other formats, see Import and Export.

## Overview

TreeSheets serialization converts the recursive `Cell`-`Grid` tree structure into a compact binary format, while deserialization reconstructs the in-memory representation. The process maintains:

- Document metadata (filename, modification state, selection) [src/document.h:11-45]()
- Hierarchical cell-grid relationships [src/document.h:116-118]()
- Embedded images with deduplication and reference counting [src/document.h:174-185]()
- Selection state preservation (via coordinate and zoom markers) [src/document.h:171-173]()
- Version compatibility across format changes [src/document.h:169-170]()

## File Format Structure

The `.cts` file format consists of multiple sections written sequentially. The header contains versioning and selection metadata, followed by raw image data, and finally the compressed cell tree.

Title: TreeSheets Binary Format (.cts)
```mermaid
graph TD
    File["**.cts File**"]
    Header["**Header Section**<br/>Magic: 'TSFF'<br/>Version: TS_VERSION"]
    Selection["**Selection Metadata**<br/>xs, ys: Write8<br/>Zoom level: Write8"]
    Images["**Image Section**<br/>Loop until 'D' marker"]
    ImageBlock["**Per-Image Block**<br/>Type: PutC ('I' or 'J')<br/>Display scale: WriteDouble<br/>Data length: Write64<br/>Raw image bytes"]
    DataMarker["**Data Section Marker**<br/>'D' byte"]
    Compressed["**Zlib Compressed Data**<br/>Cell tree recursive<br/>Tags map"]
    
    File --> Header
    Header --> Selection
    Selection --> Images
    Images --> ImageBlock
    ImageBlock -.Multiple.-> ImageBlock
    ImageBlock --> DataMarker
    DataMarker --> Compressed
```

**Sources:** [src/document.h:168-197](), [src/main.cpp:3]()

## Save Process

### Entry Point and Orchestration

The save operation begins at `Document::SaveDB()`, which coordinates writing all document components to disk. It uses `wxFFileOutputStream` for the file handle and `wxDataOutputStream` for primitive types.

Title: Document::SaveDB Data Flow
```mermaid
sequenceDiagram
    participant Caller
    participant Document as "Document::SaveDB()"
    participant FileStream as "wxFFileOutputStream"
    participant ZlibStream as "wxZlibOutputStream"
    participant Cell as "Cell::Save()"
    
    Caller->>Document: SaveDB(success, istempfile, page)
    Document->>Document: Validate filename
    Document->>FileStream: Open savefilename
    FileStream-->>Document: fos.IsOk()
    
    Document->>FileStream: Write 'TSFF'
    Document->>FileStream: Write TS_VERSION
    Document->>FileStream: Write selected.xs, ys, zoom
    
    Document->>Document: RefreshImageRefCount(true)
    loop For each image in sys->imagelist
        Note over Document, FileStream: Only if image.trefc > 0
        Document->>FileStream: Write image type, scale, length, data
    end
    
    Document->>FileStream: Write 'D' marker
    Document->>ZlibStream: Create zos(fos, 9)
    Document->>Cell: root->Save(dos, ocs)
    
    loop For each tag in tags
        Document->>ZlibStream: WriteString(tag), Write32(color)
    end
    Document->>ZlibStream: WriteString(wxEmptyString)
    
    Document->>Document: Update FileName and Status
    Document-->>Caller: Success string
```

**Sources:** [src/document.h:136-197]()

### Image Reference Counting

Before saving, the system counts references to each image in the document tree. Only images with `trefc > 0` are written to disk to minimize file size. The `savedindex` is assigned during this loop to ensure cells point to the correct image index in the file.

| Step | Operation | File Pointer |
|------|-----------|--------------|
| 1 | `RefreshImageRefCount(true)` | [src/document.h:174]() |
| 2 | Check `image.trefc` | [src/document.h:177]() |
| 3 | `fos.PutC(image.type)` | [src/document.h:178]() |
| 4 | `sos.Write64(imagelen)` | [src/document.h:181]() |
| 5 | `image.savedindex = realindex++` | [src/document.h:183]() |

**Sources:** [src/document.h:174-185]()

### Recursive Cell Serialization

Cells serialize themselves and their children recursively via `root->Save(dos, ocs)` [src/document.h:191](). The serialization format includes the cell type, colors, and content flags.

**Cell content flags:**
- `TS_TEXT` (0): Cell contains text only [src/main.cpp:39]().
- `TS_GRID` (1): Cell contains a grid only [src/main.cpp:39]().
- `TS_BOTH` (2): Cell contains both text and a grid [src/main.cpp:39]().
- `TS_NEITHER` (3): Empty cell [src/main.cpp:39]().
- `Selection Bit`: The high bit (0x80) of the content marker marks the selection [src/main.cpp:18]().

**Sources:** [src/document.h:191](), [src/main.cpp:18-39]()

## Load Process

### Entry Point and Orchestration

Loading begins at `System::LoadDB()` (not shown in full, but called in `System::Init`) [src/system.h:133](). It parses the file format and reconstructs the document structure in memory.

Title: System::LoadDB Sequence
```mermaid
sequenceDiagram
    participant Caller
    participant System as "System::LoadDB()"
    participant FileStream as "wxFFileOutputStream"
    participant ZlibStream as "wxZlibInputStream"
    participant Cell as "Cell::LoadWhich()"
    participant Document as "Document"
    
    Caller->>System: LoadDB(filename)
    System->>FileStream: Open for reading
    System->>System: Check 'TSFF' header
    System->>System: Read version, xs, ys, zoom
    
    loop Until 'D' marker
        System->>FileStream: Read image block
        System->>System: Add to sys->imagelist
    end
    
    System->>ZlibStream: Create decompressor
    System->>Cell: Recursive Load calls
    Cell-->>System: root cell pointer
    
    loop Until empty tag
        System->>ZlibStream: Read tag/color pairs
    end
    
    System->>Document: NewTabDoc()
    System->>Document: doc->InitWith(root, filename, ...)
    System-->>Caller: bool success
```

**Sources:** [src/system.h:124-148](), [src/document.h:116-120]()

### Version Compatibility

The system maintains backward compatibility by checking the version byte read from the header. The current version is defined as `TS_VERSION = 25` [src/main.cpp:3]().

| Feature | Version | Detail |
|---------|---------|--------|
| Header Magic | All | "TSFF" [src/document.h:168]() |
| Selection Size | All | `sos.Write8(selected.xs)` [src/document.h:171-172]() |
| Version Check | All | `fos.Write(&vers, 1)` [src/document.h:169-170]() |

**Sources:** [src/document.h:168-173](), [src/main.cpp:3]()

## Compression

TreeSheets uses **wxZlibOutputStream** and **wxZlibInputStream** for data compression:

- **Compression level:** 9 (maximum) [src/document.h:188]().
- **Scope:** Applied to the `root` cell hierarchy and the document `tags` map [src/document.h:191-196]().
- **Uncompressed:** Header, image data, and selection metadata are stored as raw binary before the zlib stream begins [src/document.h:168-187]().

**Sources:** [src/document.h:188-196]()

## Selection Preservation

The save/load process preserves the user's current selection and zoom state:

1. **During Save:**
   - Write selection dimensions (`selected.xs`, `selected.ys`) [src/document.h:171-172]().
   - Write zoom level based on `drawpath.size()` [src/document.h:173]().
   - The specific selected cell is marked during the recursive `root->Save` call using the `TS_SELECTION_MASK` (0x80) [src/main.cpp:18]().

2. **During Load:**
   - Selection is restored during `Document::InitWith` and `Document::InitCellSelect` [src/document.h:105-120]().

**Sources:** [src/document.h:105-120](), [src/document.h:171-173](), [src/main.cpp:18]()

## Autosave and Backup

TreeSheets implements safety mechanisms to prevent data loss:

- **Backup Strategy:** Controlled by `sys->makebaks`. If enabled, existing files are renamed before overwriting [src/system.h:29](), [src/document.h:199]().
- **Autosave:** If `sys->autosave` is true, the system periodically saves to temporary files [src/system.h:31]().
- **Temporary Files:** Uses `treesheets::System::TmpName(filename)` to avoid corrupting the original file if a save is interrupted [src/document.h:147]().
- **Timer:** `every_second_timer` triggers `sys->SaveCheck()` every 1000ms [src/system.h:52-57]().

**Sources:** [src/system.h:29-31](), [src/system.h:52-57](), [src/document.h:147-152]()

## Error Handling

The load and save processes include validation for file integrity:

- **Write Failure:** If `fos.IsOk()` fails, the system prompts the user to save at a different location [src/document.h:153-162]().
- **Zlib Errors:** `zos.IsOk()` is checked before writing the compressed cell tree [src/document.h:189]().
- **Temporary Success:** `tmpsavesuccess` flag tracks the state of background autosaves [src/document.h:41]().

**Sources:** [src/document.h:41](), [src/document.h:152-164](), [src/document.h:188-189]()

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/translations/de/ts.mo
- TS/translations/de/ts.po
- src/document.h
- src/main.cpp
- src/system.h

</details>



This document describes TreeSheets' file import and export capabilities, which allow users to exchange data with external applications and formats. TreeSheets can export documents to various formats (XML, HTML, CSV, PNG, text) and import data from XML and text-based formats.

For information about TreeSheets' native `.cts` file format and serialization, see [8.1 Native Format (.cts)](). For document persistence and autosave functionality, see [8.2 Serialization and Deserialization]().

---

## Overview

The import/export system provides two primary capabilities:

1.  **Export**: Converting the hierarchical cell-grid structure to external formats.
2.  **Import**: Parsing external file formats and constructing TreeSheets cell hierarchies.

The system is integrated into the Document menu and can be triggered via keyboard shortcuts or menu actions. Exports can optionally be automated on every save via the `autohtmlexport` setting [src/system.h:39]().

**Sources**: [src/document.h:136-197](), [src/system.h:39]()

---

## Export System Architecture

### Export Action Flow

The following diagram illustrates the data flow from a user action to the final file system output.

Title: Export Execution Pipeline
```mermaid
sequenceDiagram
    participant User
    participant DocumentAction["Document::Action()"]
    participant ExportFunc["Document::Export()"]
    participant ExportFileFunc["Document::ExportFile()"]
    participant CellToText["Cell::ToText()"]
    participant FileSystem["wxFFileOutputStream"]

    User->>DocumentAction: Menu: File > Export > [Format]
    DocumentAction->>ExportFunc: Action ID (A_EXPXML, A_EXPHTMLT, etc.)
    ExportFunc->>ExportFunc: "wxFileSelector()" - prompt for filename
    alt User cancels
        ExportFunc-->>DocumentAction: "Export cancelled."
    else User provides filename
        ExportFunc->>ExportFileFunc: filename, action, currentview=true
        ExportFileFunc->>ExportFileFunc: Set "exportroot = currentdrawroot" or "root"
        
        alt action == A_EXPIMAGE (A_SAVE_AS_PNG/JPEG)
            ExportFileFunc->>ExportFileFunc: "GetBitmap()" - render to wxBitmap
            ExportFileFunc->>FileSystem: "wxBitmap::SaveFile()"
        else Text-based formats
            ExportFileFunc->>CellToText: "exportroot->ToText(action)"
            CellToText-->>ExportFileFunc: Formatted string content
            ExportFileFunc->>ExportFileFunc: Add format-specific headers/footers
            ExportFileFunc->>FileSystem: Write text file
        end
        
        FileSystem-->>ExportFileFunc: Write status
        ExportFileFunc-->>ExportFunc: Success/error message
        ExportFunc-->>DocumentAction: Status message
    end
```

**Sources**: [src/document.h:11-36](), [src/document.h:136-197]()

---

### Export Formats and Actions

TreeSheets maps specific integer constants to export formats. These are handled within `Document::Action` and dispatched to `ExportFile`.

| Action Constant | Format | Description | File Extension |
|:---|:---|:---|:---|
| `A_EXPXML` | XML | Hierarchical XML representation with cell/grid/row elements | `.xml` |
| `A_EXPHTMLT` | HTML Table | HTML document with nested tables | `.html` |
| `A_EXPHTMLTI` | HTML Table + Images | HTML with embedded images (inline base64) | `.html` |
| `A_EXPHTMLTE` | HTML Table + External Images | HTML with images saved as separate files | `.html` |
| `A_EXPHTMLB` | HTML Bullets | HTML with bulleted lists | `.html` |
| `A_EXPHTMLO` | HTML Outline | HTML with nested ordered lists | `.html` |
| `A_EXPTEXT` | Plain Text | Simple text representation | `.txt` |
| `A_EXPCSV` | CSV | Comma-separated values (flat grids only) | `.csv` |
| `A_SAVE_AS_PNG` | PNG Image | Rendered bitmap of document | `.png` |
| `A_SAVE_AS_JPEG` | JPEG Image | Rendered bitmap of document | `.jpg` |

**Sources**: [src/main.cpp:54-60](), [src/main.cpp:191](), [src/main.cpp:234-235]()

---

### Export Functions

#### Document::Export()
Interactive export wrapper that utilizes `wxFileSelector` to determine the destination path before calling `ExportFile`.

#### Document::ExportFile()
This function contains the core logic for generating the export content.
1.  **Scope Determination**: It sets the `exportroot` to `currentdrawroot` [src/document.h:31]() if the user is exporting a zoomed view, otherwise it uses the document `root` [src/document.h:13]().
2.  **Image Handling**: For image actions, it uses `GetBitmap()` and saves via `wxBitmap::SaveFile`.
3.  **Text Conversion**: For other formats, it calls `exportroot->ToText(0, Selection(), action)`.
4.  **Formatting**: It wraps the generated text in format-specific headers (e.g., XML prolog or HTML CSS styles).

**Sources**: [src/document.h:13-31]()

---

### Format-Specific Implementation Details

#### XML Output
TreeSheets generates a standard XML header and DTD to define the hierarchical relationship between cells, grids, and rows. Text content is escaped to handle special characters.

#### HTML Output
HTML exports include basic CSS styling for tables and borders to preserve the visual structure of the grid. Images can be embedded as Base64 strings or linked as external files.

#### CSV Export Restriction
The CSV format is inherently flat. TreeSheets enforces this by checking the depth of the grid before exporting. If the hierarchy depth is greater than 1, it returns an error message indicating the grid is not flat.

**Sources**: [src/main.cpp:191](), [src/document.h:136-197]()

---

### Auto-Export Feature

TreeSheets supports automatic HTML export every time the document is saved if the `autohtmlexport` setting is enabled [src/system.h:39]().

**Implementation**: In `Document::SaveDB` [src/document.h:136](), after the native `.cts` file is successfully written to a `wxFFileOutputStream` [src/document.h:152](), the system checks `sys->autohtmlexport` [src/system.h:39](). If non-zero, it triggers an HTML export using the current filename with a `.html` extension.

**Sources**: [src/document.h:136-197](), [src/system.h:39]()

---

## Import System Architecture

### Import Process Logic

The import system maps external structured data back into the `Cell` and `Grid` classes.

Title: Data Import Flow
```mermaid
graph TB
    subgraph "System::Import(filename, action)"
        [Start] --> TypeCheck{"Action Type?"}
        
        TypeCheck -- "A_IMPXML" --> XMLProc["wxXmlDocument::Load"]
        XMLProc --> XMLInit["InitDB(1)"]
        XMLInit --> FillXML["FillXML(recursive)"]
        
        TypeCheck -- "A_IMPTXTI" --> TextProc["wxFFile::ReadAll"]
        TextProc --> TextInit["InitDB(1)"]
        TextInit --> FillRows["FillRows(recursive)"]
        
        TypeCheck -- "A_IMPCSV" --> CSVProc["wxFFile::ReadAll"]
        CSVProc --> CSVInit["InitDB(lines)"]
        CSVImp["Grid::CSVImport"]
    end

    FillXML --> CellClass["Cell"]
    FillRows --> GridClass["Grid"]
    CSVImp --> GridClass
```

**Sources**: [src/system.h:124-184](), [src/main.cpp:88-93]()

### Key Import Functions

#### System::Import()
The primary entry point for importing files. It handles XML parsing via `wxXmlDocument` and text parsing by tokenizing the input string into lines.

#### System::FillXML()
A recursive function that traverses an XML node tree. It maps elements named "grid", "row", and "cell" to their respective TreeSheets counterparts.

#### System::FillRows()
Used for importing indented text. It calculates the hierarchy based on the number of leading tabs or spaces in each line.

**Sources**: [src/system.h:124-184]()

---

## Image Export and Rendering

### Document::GetBitmap()
This function creates a `wxBitmap` of the entire document (or current view).
1.  It calculates the required size using the document's bounding box.
2.  It initializes a `wxMemoryDC` and clears it with the background color [src/document.h:103]().
3.  It calls `root->Render` on the DC to draw the cell hierarchy.

### Image Formats
TreeSheets supports PNG and JPEG for image storage and export. During the save process in `SaveDB`, images in the `sys->imagelist` [src/system.h:18] are iterated, and their raw data is written to the file stream [src/document.h:176-185](). The supported types are mapped in `imagetypes` [src/main.cpp:32-33]().

| ID | Format | MIME Type |
|:---|:---|:---|
| 'I' | PNG | image/png |
| 'J' | JPEG | image/jpeg |

**Sources**: [src/document.h:103](), [src/document.h:176-185](), [src/system.h:18](), [src/main.cpp:32-33]()

---

## Error Handling

Import and export operations include checks for file system availability and format validity:
- **Write Errors**: Checked via `fos.IsOk()` during `SaveDB` [src/document.h:153]().
- **Zlib Errors**: Checked during compressed stream creation in `SaveDB` [src/document.h:189]().
- **Save Failures**: If writing fails, TreeSheets prompts the user to save at a different location [src/document.h:156-162]().

**Sources**: [src/document.h:153-162](), [src/document.h:189]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/personel_file.cts
- TS/examples/todo_calendar.cts
- TS/examples/tutorial-pt_BR.cts
- TS/examples/tutorial.cts
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot

</details>



This document provides a high-level overview of the example files, interactive tutorials, and demonstration content included with TreeSheets. These materials serve as both learning aids for new users and functional templates for common data organization tasks.

For detailed information on specific areas, see the following child pages:
- [Tutorial Content](#9.1) — Explains the interactive tutorial system, localized `.cts` files, and how they are integrated into the application's help system.
- [Example Files](#9.2) — Documents the variety of provided examples, including project management templates, calendars, and community-contributed documents.

---

## Overview

TreeSheets includes a comprehensive set of example files designed to showcase the versatility of the hierarchical grid model. These files are located in the `TS/examples/` directory and are used by the application to provide immediate value to users upon installation. The system distinguishes between **Interactive Tutorials**, which teach application mechanics, and **Example Templates**, which demonstrate real-world use cases like scheduling, budgeting, and data analysis. These files utilize the `TSFF` (TreeSheets File Format) binary header followed by zlib-compressed data [TS/examples/tutorial.cts:1]().

**Sources:** [TS/examples/tutorial.cts:1](), [TS/examples/personel_file.cts:1](), [TS/examples/todo_calendar.cts:1](), [TS/examples/tutorial-pt_BR.cts:1]()

---

## System Architecture for Examples

The following diagram illustrates how the TreeSheets application maps internal system names to the physical example files and the core code entities responsible for loading them.

### Example Loading Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User selects 'Interactive tutorial'"]
        ExampleFile["Example File (.cts)"]
    end

    subgraph "Code Entity Space"
        TSApp["TSApp Class"]
        SystemLoad["System::LoadDB()"]
        DocInit["Document::InitWith()"]
        GridLoad["Grid::LoadWhich()"]
        CellTree["Cell/Grid Tree"]
    end

    subgraph "FileSystem Space"
        TutorialFile["TS/examples/tutorial.cts"]
        PersonnelFile["TS/examples/personel_file.cts"]
        CalendarFile["TS/examples/todo_calendar.cts"]
        BR_Tutorial["TS/examples/tutorial-pt_BR.cts"]
    end

    UserAction --> TSApp
    TSApp --> SystemLoad
    SystemLoad --> TutorialFile
    SystemLoad --> PersonnelFile
    SystemLoad --> CalendarFile
    SystemLoad --> BR_Tutorial
    
    TutorialFile --> GridLoad
    PersonnelFile --> GridLoad
    CalendarFile --> GridLoad
    BR_Tutorial --> GridLoad
    
    GridLoad --> CellTree
    CellTree --> DocInit
    DocInit --> Document["Active Document Tab"]
```

**Sources:** [TS/examples/tutorial.cts:1-14](), [TS/examples/todo_calendar.cts:1-10](), [TS/examples/personel_file.cts:1-16](), [TS/examples/tutorial-pt_BR.cts:1-10]()

---

## Included Content Categories

The examples and tutorials are categorized based on their complexity and intended use. This organization allows users to progress from basic navigation to advanced data manipulation.

### Content Taxonomy

| Category | Description | Key Files |
|:---|:---|:---|
| **Core Tutorials** | Interactive guides for learning navigation, formatting, and grid manipulation. | `tutorial.cts`, `tutorial-pt_BR.cts` |
| **Business/Data** | Templates for personnel management and reference material. | `personel_file.cts` |
| **Planning** | Tools for time management and task organization. | `todo_calendar.cts` |
| **Reference** | Documentation on the translation system and available strings. | `ts.pot`, `readme_translations.txt` |

**Sources:** [TS/examples/personel_file.cts:1](), [TS/examples/todo_calendar.cts:1](), [TS/examples/tutorial.cts:1](), [TS/translations/ts.pot:1](), [TS/translations/readme_translations.txt:1]()

---

## Localization and Internationalization

TreeSheets supports localized tutorials to assist non-English speaking users. The application logic detects the system locale and attempts to load a corresponding tutorial file. The repository includes specific localized versions for Brazilian Portuguese (`tutorial-pt_BR.cts`) [TS/examples/tutorial-pt_BR.cts:1](), among others. These files contain localized instructions while maintaining the same hierarchical grid structure and embedded image assets as the original English version [TS/examples/tutorial.cts:1-14](). 

Translation work for the UI itself is managed via Gettext `.po` and `.mo` files located in the `TS/translations/` directory [TS/translations/pt_BR/ts.po:1-20](). The `ts.pot` file serves as the main template for extracting strings from source code [TS/translations/ts.pot:1-31](), while `readme_translations.txt` documents the workflow using `xgettext`, `msginit`, and `msgfmt` [TS/translations/readme_translations.txt:3-14]().

### Locale-to-Entity Mapping

```mermaid
graph LR
    subgraph "User Locale"
        LocaleBR["Portuguese (pt_BR)"]
        LocaleEN["English (en)"]
    end

    subgraph "Code Entity: System::LoadDB"
        FileMatch{"File Matcher"}
    end

    subgraph "Codebase Entities (Files)"
        BR_File["TS/examples/tutorial-pt_BR.cts"]
        EN_File["TS/examples/tutorial.cts"]
        PO_File["TS/translations/pt_BR/ts.po"]
    end

    LocaleBR --> FileMatch
    LocaleEN --> FileMatch

    FileMatch --> BR_File
    FileMatch --> EN_File
    LocaleBR -.-> PO_File
```

For more details on how these files are structured and how the interactive tutorial system functions, see [Tutorial Content](#9.1).

**Sources:** [TS/examples/tutorial.cts:1](), [TS/examples/tutorial-pt_BR.cts:1](), [TS/translations/pt_BR/ts.po:1-20](), [TS/translations/readme_translations.txt:1-25](), [TS/translations/ts.pot:1-31]()

---

## Example Usage and Templates

Beyond tutorials, the `examples/` directory contains functional templates. These files demonstrate the use of hierarchical grids for organizing complex information and often include embedded images (PNG data) within the `TSFF` binary structure [TS/examples/personel_file.cts:1]().

- **Personnel Management**: Uses nested grids to organize staff data, contact info, and roles. It serves as a demonstration of TreeSheets as a lightweight database [TS/examples/personel_file.cts:1-16]().
- **Todo Calendars**: Shows how TreeSheets can be used as a flexible alternative to traditional scheduling software, utilizing specific grid layouts for daily and weekly time management [TS/examples/todo_calendar.cts:1-20]().
- **HTML Documentation**: Localized HTML files (e.g., `tutorial-pt_BR.html`) provide an alternative web-based introduction to the tool's features, covering basic concepts like subgrids and selection [TS/docs/tutorial-pt_BR.html:1-92]().

For a full list of available templates and their features, see [Example Files](#9.2).

**Sources:** [TS/examples/personel_file.cts:1-16](), [TS/examples/todo_calendar.cts:1-20](), [TS/docs/tutorial-pt_BR.html:45-92]()

---

# Page: Tutorial Content

# Tutorial Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/operation-reference-ko.cts
- TS/examples/operation-reference.cts
- TS/examples/personel_file.cts
- TS/examples/todo_calendar.cts
- TS/examples/tutorial-de.cts
- TS/examples/tutorial-fr.cts
- TS/examples/tutorial-ko.cts
- TS/examples/tutorial-pt_BR.cts
- TS/examples/tutorial-sp.cts
- TS/examples/tutorial-vi.cts
- TS/examples/tutorial-zh.cts
- TS/examples/tutorial.cts
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot

</details>



## Purpose and Scope

This document describes the interactive tutorial system and localized tutorial files in TreeSheets. The tutorial system provides users with hands-on learning content through native `.cts` files that demonstrate the hierarchical grid model, formatting, and navigation. It explains the relationship between the binary tutorial documents and the localized file variants stored within the codebase, as well as the translation workflow for tutorial-related UI strings.

---

## Tutorial System Overview

TreeSheets provides an interactive learning experience using its own native file format. The system is comprised of:

1.  **Interactive Tutorials**: Native `.cts` documents (e.g., `tutorial.cts`, `tutorial-fr.cts`) that users interact with directly. These files use the TreeSheets File Format (TSFF) [TS/examples/tutorial.cts:1]().
2.  **Localized Content**: Language-specific versions of the tutorial and reference documents stored in `TS/examples/`. These are selected based on the user's language settings.
3.  **Operation References**: Specialized documents like `operation-reference.cts` that serve as a comprehensive guide to application commands [TS/examples/operation-reference.cts:1]().
4.  **UI Localization**: A Gettext-based system for translating the menus and dialogs that guide the user through the tutorial [TS/translations/ts.pot:1-18]().

**Sources:** [TS/examples/tutorial.cts:1](), [TS/examples/operation-reference.cts:1](), [TS/translations/ts.pot:1-18]().

---

## Tutorial File Architecture

The tutorial system bridges the gap between static example files and the runtime document model.

```mermaid
graph TD
    subgraph "Filesystem Space (TS/examples/)"
        T_EN["tutorial.cts (English/Default)"]
        T_FR["tutorial-fr.cts (French)"]
        T_DE["tutorial-de.cts (German)"]
        T_KO["tutorial-ko.cts (Korean)"]
        T_ZH["tutorial-zh.cts (Chinese)"]
        T_SP["tutorial-sp.cts (Spanish)"]
        T_PT["tutorial-pt_BR.cts (Portuguese)"]
        T_VI["tutorial-vi.cts (Vietnamese)"]
        OP_REF["operation-reference.cts"]
    end

    subgraph "Code Entity Space (src/)"
        TSApp["TSApp Class"]
        Document["Document Class"]
        System["System Class"]
        Cell["Cell Class"]
    end

    TSApp -->| "Initializes" | System
    System -->| "Triggers Load" | Document
    Document -->| "Parses TSFF Header" | T_EN
    Document -->| "Recursive Deserialization" | Cell
    Cell -->| "Contains Data/Grids" | T_FR
    
    style T_EN stroke-width:2px
    style Document stroke-width:2px
    style Cell stroke-width:2px
```

**Diagram: Tutorial File to Code Association**

Tutorial files are binary documents starting with the `TSFF` magic string [TS/examples/tutorial.cts:1](). They contain a recursive structure of grids and cells, often with embedded binary assets.

### Localized Tutorial Variants
TreeSheets includes pre-translated tutorial files to support its global user base:

| File Name | Language | Primary Content |
| :--- | :--- | :--- |
| `tutorial.cts` | English | Base tutorial [TS/examples/tutorial.cts:1]() |
| `tutorial-fr.cts` | French | Localized French tutorial [TS/examples/tutorial-fr.cts:1]() |
| `tutorial-de.cts` | German | Localized German tutorial [TS/examples/tutorial-de.cts:1]() |
| `tutorial-ko.cts` | Korean | Localized Korean tutorial [TS/examples/tutorial-ko.cts:1]() |
| `tutorial-zh.cts` | Chinese | Localized Chinese tutorial [TS/examples/tutorial-zh.cts:1]() |
| `tutorial-sp.cts` | Spanish | Localized Spanish tutorial [TS/examples/tutorial-sp.cts:1]() |
| `tutorial-pt_BR.cts` | Brazilian Portuguese | Localized Portuguese tutorial [TS/examples/tutorial-pt_BR.cts:1]() |
| `tutorial-vi.cts` | Vietnamese | Localized Vietnamese tutorial [TS/examples/tutorial-vi.cts:1]() |

**Sources:** [TS/examples/tutorial.cts:1](), [TS/examples/tutorial-fr.cts:1](), [TS/examples/tutorial-de.cts:1](), [TS/examples/tutorial-ko.cts:1](), [TS/examples/tutorial-zh.cts:1](), [TS/examples/tutorial-sp.cts:1](), [TS/examples/tutorial-pt_BR.cts:1](), [TS/examples/tutorial-vi.cts:1]().

---

## Data Flow and Media Integration

Tutorials utilize the full range of TreeSheets features, including embedded images and complex grid nesting, to demonstrate application capabilities.

```mermaid
graph LR
    subgraph "Binary Stream (TSFF)"
        Header["'TSFF' Magic Bytes"]
        PNG_Header["IHDR (PNG Header)"]
        PNG_Data["IDAT (Image Data)"]
        Cell_Data["Cell/Grid Content"]
    end
    
    subgraph "Runtime Objects"
        Doc["Document Object"]
        ImgList["System::imagelist"]
        RootCell["Document::rootcell"]
    end

    Header -->| "Verified by" | Doc
    PNG_Header -->| "Loaded into" | ImgList
    PNG_Data -->| "Loaded into" | ImgList
    Cell_Data -->| "Populates" | RootCell
```

**Diagram: Tutorial Asset Loading Flow**

### Embedded Media Implementation
Tutorials extensively use embedded PNG images to illustrate UI concepts. These images are stored as standard PNG chunks within the `.cts` stream.
*   **PNG Headers**: Files contain `IHDR` chunks defining image dimensions and bit depth [TS/examples/tutorial.cts:3](), [TS/examples/tutorial-ko.cts:3]().
*   **Data Chunks**: Image data is stored in `IDAT` chunks [TS/examples/tutorial.cts:5](), [TS/examples/tutorial-fr.cts:3](), [TS/examples/tutorial-pt_BR.cts:17]().
*   **Termination**: Images conclude with `IEND` chunks before the next cell data block begins [TS/examples/tutorial.cts:14]().

**Sources:** [TS/examples/tutorial.cts:3-14](), [TS/examples/tutorial-fr.cts:3](), [TS/examples/tutorial-ko.cts:3-14](), [TS/examples/tutorial-pt_BR.cts:17]().

---

## UI Localization and Translation Workflow

While the tutorial content is inside `.cts` files, the instructions and menu items required to navigate the tutorial are localized via the Gettext system.

### Translation Files and Tools
*   **`ts.pot`**: The Portable Object Template containing all translatable strings extracted from the source [TS/translations/ts.pot:7-18]().
*   **`.po` files**: Language-specific translation files (e.g., `pt_BR/ts.po`) [TS/translations/pt_BR/ts.po:7-21]().
*   **`.mo` files**: Compiled binary versions used by the application at runtime [TS/translations/pt_BR/ts.mo:1]().

### Localized Tutorial UI Strings
Example of localized strings used during tutorial interaction:
*   **English**: `Adds a grid to the selected cell` [TS/translations/ts.pot:253]().
*   **Portuguese**: `Adiciona uma grade à célula selecionada` [TS/translations/pt_BR/ts.po:262]().

### Localization Workflow
The localization process involves standard Gettext utilities [TS/translations/readme_translations.txt:3-9]():
1.  **Extraction**: Extracting strings from source code to update the `ts.pot` template [TS/translations/readme_translations.txt:10-11]().
2.  **Initialization**: Creating a new language `.po` file using `msginit` [TS/translations/readme_translations.txt:13-17]().
3.  **Merging**: Updating existing translations with new template strings using `msgmerge` [TS/translations/readme_translations.txt:19-21]().
4.  **Compilation**: Converting `.po` text files into binary `.mo` files using `msgfmt` [TS/translations/readme_translations.txt:23-24]().

**Sources:** [TS/translations/ts.pot:253](), [TS/translations/pt_BR/ts.po:262](), [TS/translations/readme_translations.txt:3-24]().

---

## Interactive Content Structure

The tutorial content is organized to teach users the fundamental operations of TreeSheets through a "learn by doing" approach.

### Key Learning Modules
1.  **Grid Navigation**: Teaching users how to move the selection between parent and child cells.
2.  **Hierarchical Insertion**: Demonstrating how to insert a new grid into an existing cell to create hierarchy.
3.  **Formatting and Style**: Showing how to apply colors and text styles, often using embedded images as visual aids [TS/examples/tutorial.cts:3-11]().
4.  **Reference Material**: The `operation-reference.cts` file provides a deep dive into keyboard shortcuts and advanced commands [TS/examples/operation-reference.cts:1]().

### Specialized Example Files
Beyond the basic tutorial, the `TS/examples/` directory contains specialized content:
*   **`todo_calendar.cts`**: Demonstrates using TreeSheets for task management and scheduling [TS/examples/todo_calendar.cts:1]().
*   **`personel_file.cts`**: Shows data organization for HR or contact management [TS/examples/personel_file.cts:1]().
*   **`operation-reference-ko.cts`**: A localized Korean version of the command reference [TS/examples/operation-reference-ko.cts:1]().
*   **`tutorial-pt_BR.html`**: A web-based version of the tutorial content specifically for Brazilian Portuguese users [TS/docs/tutorial-pt_BR.html:5-52]().

**Sources:** [TS/examples/tutorial.cts:1-14](), [TS/examples/operation-reference.cts:1](), [TS/examples/todo_calendar.cts:1](), [TS/examples/personel_file.cts:1](), [TS/examples/operation-reference-ko.cts:1](), [TS/docs/tutorial-pt_BR.html:5-52]().

---

# Page: Example Files

# Example Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/examples/complex_eval.cts
- TS/examples/contrib/Procrastination.cts
- [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted-ko.cts](TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted-ko.cts)
- [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted.cts](TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted.cts)
- [TS/examples/contrib/help/treesheet menu including images landscape final-ko.cts](TS/examples/contrib/help/treesheet menu including images landscape final-ko.cts)
- [TS/examples/contrib/help/treesheet menu including images landscape final.cts](TS/examples/contrib/help/treesheet menu including images landscape final.cts)
- TS/examples/contrib/structogram-quicksort.cts
- TS/examples/imported_from_xml_examples/plant_catalog.cts
- TS/examples/sales.cts
- TS/examples/simple_graph.cts
- TS/examples/work_breakdown_structure.cts
- TS/readme-ko.html

</details>



## Purpose and Scope

This page documents the example TreeSheets files included with the distribution, covering unicode test files, help documents, community-contributed examples, and technical demonstrations of the evaluation engine. These files serve as demonstrations of TreeSheets features, reference materials, and testing resources for the `TSFF` (TreeSheets File Format) and the `Evaluator` system.

## Example Files Directory Structure

The example files are organized in a hierarchical directory structure within the TreeSheets distribution, categorized by their primary function. Localized versions (e.g., Korean `-ko`) are included to support internationalization.

```mermaid
graph TB
    Root["TS/examples/"]
    
    Eval["complex_eval.cts"]
    Sales["sales.cts"]
    WBS["work_breakdown_structure.cts"]
    Graph["simple_graph.cts"]
    
    Imported["TS/examples/imported_from_xml_examples/"]
    Plants["plant_catalog.cts"]
    
    Contrib["TS/examples/contrib/"]
    Struct["structogram-quicksort.cts"]
    Proc["Procrastination.cts"]
    
    Help["TS/examples/contrib/help/"]
    MenuHelp["treesheet menu including images landscape final.cts"]
    MenuHelpKO["treesheet menu including images landscape final-ko.cts"]
    KeyRef["treesheet key quick reference (by WiM) 3 posted.cts"]
    KeyRefKO["treesheet key quick reference (by WiM) 3 posted-ko.cts"]
    
    Root --> Eval
    Root --> Sales
    Root --> WBS
    Root --> Graph
    Root --> Imported
    
    Imported --> Plants
    
    Root --> Contrib
    Contrib --> Struct
    Contrib --> Proc
    Contrib --> Help
    
    Help --> MenuHelp
    Help --> MenuHelpKO
    Help --> KeyRef
    Help --> KeyRefKO
```

Sources: [TS/examples/complex_eval.cts:1](), [TS/examples/work_breakdown_structure.cts:1](), [TS/examples/contrib/help/treesheet menu including images landscape final-ko.cts:1](), [TS/examples/simple_graph.cts:1](), [TS/examples/sales.cts:1](), [TS/examples/imported_from_xml_examples/plant_catalog.cts:1]()

## Example File Categories

### Formula and Evaluation Examples
These files demonstrate the TreeSheets evaluation engine, showing how cells can contain code, variables, and mathematical operations.

| File Name | Description | Key Features Demonstrated |
|-----------|-------------|---------------------------|
| `complex_eval.cts` | Advanced formula testing | Recursive evaluation, cross-grid references, and complex data types [TS/examples/complex_eval.cts:1-7]() |
| `simple_graph.cts` | Graphing demonstration | Basic visual representation of data relationships [TS/examples/simple_graph.cts:1-3]() |
| `sales.cts` | Business data example | Tabular data with potential for sum/calculation logic [TS/examples/sales.cts:1-2]() |

Sources: [TS/examples/complex_eval.cts:1-7](), [TS/examples/simple_graph.cts:1-3](), [TS/examples/sales.cts:1-2]()

### Help and Reference Documentation
Community-contributed help files provide visual reference guides and keyboard shortcuts. These are unique because they often contain heavy use of embedded images to explain the UI.

*   **`treesheet menu including images landscape final.cts`**: A visual guide to the TreeSheets menu system. It contains numerous embedded PNG resources with headers like `IHDR` and `IDAT` chunks [TS/examples/contrib/help/treesheet menu including images landscape final.cts:1-11]().
*   **`treesheet menu including images landscape final-ko.cts`**: The Korean localized version of the menu guide, containing identical embedded image structures but with localized text grids [TS/examples/contrib/help/treesheet menu including images landscape final-ko.cts:1-4]().
*   **`treesheet key quick reference (by WiM) 3 posted.cts`**: A reference sheet for keyboard shortcuts, utilizing hierarchical grids to categorize commands. It includes large embedded PNG data [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted.cts:1-11]().
*   **`treesheet key quick reference (by WiM) 3 posted-ko.cts`**: The Korean localized version of the keyboard reference [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted-ko.cts:1-11]().

**Embedded Resource Structure:**
These help files utilize the `TSFF` format's ability to store raw PNG data. The file parser identifies these by the `\x89PNG` signature.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Parser["Document::LoadWhich()"]
        ImgLoad["Doc::ImageLoader"]
        PNG_Sig["0x89 0x50 0x4E 0x47"]
    end
    
    subgraph "Natural Language Space"
        File["treesheet menu...cts"]
        Header["TSFF Magic Bytes"]
        PNG["Embedded PNG Blobs"]
    end
    
    File --> Header
    Header --> Parser
    Parser --> PNG_Sig
    PNG_Sig --> PNG
    PNG --> ImgLoad
```

Sources: [TS/examples/contrib/help/treesheet menu including images landscape final.cts:1-10](), [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted.cts:1-11](), [TS/examples/contrib/help/treesheet menu including images landscape final-ko.cts:1-4]()

### Localized Documentation
TreeSheets includes localized introductory files and HTML documentation for different regions.

*   **`readme-ko.html`**: A Korean localized landing page and documentation file. It uses standard HTML structure and references external images like `treesheets_logo.png` [TS/readme-ko.html:1-159]().

Sources: [TS/readme-ko.html:1-159]()

### General Templates and Organization
These files demonstrate standard organizational use cases and data import results.

*   **`plant_catalog.cts`**: An example of data imported from XML, showing how TreeSheets handles structured catalog data [TS/examples/imported_from_xml_examples/plant_catalog.cts:1-7]().
*   **`work_breakdown_structure.cts`**: Demonstrates project management hierarchies and task decomposition [TS/examples/work_breakdown_structure.cts:1-5]().

Sources: [TS/examples/imported_from_xml_examples/plant_catalog.cts:1-7](), [TS/examples/work_breakdown_structure.cts:1-5]()

### Community Contributions (Contrib)
General-purpose templates and creative uses of the grid system.

*   **`structogram-quicksort.cts`**: Uses the hierarchical grid to represent a Nassi-Shneiderman diagram (structogram) for the Quicksort algorithm [TS/examples/contrib/structogram-quicksort.cts:1]().
*   **`Procrastination.cts`**: A psychological task-management example using nested grids [TS/examples/contrib/Procrastination.cts:1-7]().

Sources: [TS/examples/contrib/structogram-quicksort.cts:1](), [TS/examples/contrib/Procrastination.cts:1-7]()

## Technical Implementation of Example Loading

When a user opens an example file, the data flows through the system's persistence layer. The `TSFF` (TreeSheets File Format) signature is the primary identifier.

```mermaid
sequenceDiagram
    participant UI as "wxWidgets Menu"
    participant Sys as "System::LoadDB"
    participant Z as "Zlib Decompressor"
    participant Doc as "Document::LoadWhich"
    participant Grid as "Grid::LoadWhich"

    UI->>Sys: "File Path String"
    Sys->>Sys: "Check 'TSFF' Magic Bytes"
    Sys->>Z: "Pass Compressed Buffer"
    Z-->>Sys: "Decompressed Stream"
    Sys->>Doc: "Initialize Loading"
    Doc->>Grid: "Recursive Load"
    Grid-->>Doc: "Root Grid Object"
    Doc-->>Sys: "Document Object"
    Sys->>UI: "Refresh Canvas"
```

**Key Code Points:**
*   The `TSFF` header is validated at the start of every native file [TS/examples/complex_eval.cts:1]().
*   Images are stored as raw PNG streams within the binary data, identified by the standard PNG header starting with `\x89PNG` [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted.cts:3]().

Sources: [TS/examples/complex_eval.cts:1](), [TS/examples/contrib/help/treesheet menu including images landscape final.cts:1-4](), [TS/examples/contrib/help/treesheet key quick reference (by WiM) 3 posted.cts:1-3]()

## Summary of Included Examples

| Category | Representative File | Primary Use Case |
|:---|:---|:---|
| **Evaluation** | `complex_eval.cts` | Testing formula logic and cell types |
| **Documentation** | `treesheet menu...cts` | Onboarding new users visually |
| **Logic** | `structogram-quicksort.cts` | Visualizing algorithms and flowcharts |
| **Project Mgmt** | `work_breakdown_structure.cts` | Hierarchical task organization |
| **Import Testing**| `plant_catalog.cts` | Verifying XML to CTS conversion |

Sources: [TS/examples/complex_eval.cts:1](), [TS/examples/work_breakdown_structure.cts:1](), [TS/examples/imported_from_xml_examples/plant_catalog.cts:1]()

---

# Page: Project Documentation

# Project Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- TODO.txt
- TS/docs/donations.html
- TS/readme.html

</details>



This page provides an overview of TreeSheets project documentation, development processes, and sources of information for contributors and maintainers. For specific planned features and enhancement ideas, see [Roadmap and TODO](#10.1). For current bugs and platform-specific issues, see [Known Issues](#10.2).

## Purpose and Scope

This documentation covers:

- **Project structure**: Organization of source code, resources, and documentation.
- **Development processes**: Version management, release workflows, and CI/CD.
- **Contributing guidelines**: Code standards and submission requirements.
- **Documentation sources**: Where to find information about features, bugs, and development plans.

For build system configuration, see [Build Configuration](#5.1). For CI/CD implementation details, see [CI/CD Pipeline](#5.3).

## Project Structure

TreeSheets follows a clear directory organization that separates source code, user-facing resources, and platform-specific files.

### Directory Layout

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/<br/>C++ Source Code"]
    Root --> TS["TS/<br/>User-Facing Files"]
    Root --> Github[".github/<br/>CI/CD Workflows"]
    Root --> Config["Build Configuration"]
    
    Src --> MainCpp["main.cpp<br/>Application Entry"]
    Src --> Headers["*.h Headers"]
    Src --> Impl["Implementation Files"]
    
    TS --> Docs["docs/<br/>Documentation"]
    TS --> Examples["examples/<br/>Tutorial Files"]
    TS --> Images["images/<br/>UI Resources"]
    TS --> Scripts["scripts/<br/>Lobster Scripts"]
    TS --> Translations["translations/<br/>Gettext Catalogs"]
    
    Config --> CMake["CMakeLists.txt"]
    Config --> TODO["TODO.txt"]
    Config --> README["README.md"]
```

**Sources:** [TODO.txt:1-176](), [TS/readme.html:211-244]()

### Key Directories

| Directory | Purpose | Install Location |
|-----------|---------|------------------|
| `src/` | C++ source code (headers and implementation) | Compiled into executable |
| `TS/docs/` | User documentation (HTML files) | Application Doc Dir |
| `TS/examples/` | Tutorial and example files | Application Doc Dir |
| `TS/images/` | Icons, toolbar images, UI resources | Application Data Dir |
| `TS/scripts/` | Lobster script examples | Application Data Dir |
| `TS/translations/` | Compiled `.mo` translation catalogs | Platform-specific locale paths |

**Sources:** [TS/readme.html:211-244](), [TODO.txt:65-65]()

## Version Management

TreeSheets uses a versioning scheme that tracks both major releases and continuous development. The native file format version is managed independently of the application version to ensure backward compatibility.

### File Format Versioning
The `.cts` binary format uses a specific version identifier to manage the structure of serialized `Cell` and `Grid` objects.

```mermaid
graph LR
    subgraph "File Structure Persistence"
        Header["magic: 'TSFF'"]
        Ver["version_id"]
    end
    
    Ver --> Reader["Document::Load"]
    Reader --> CellData["class Cell"]
    Reader --> GridData["class Grid"]
    Reader --> ImageData["class Image"]
```

**Sources:** [TODO.txt:77-80](), [TODO.txt:138-141]()

## Development Workflow

### Contributing Process

TreeSheets follows specific contribution guidelines to maintain code quality and consistency.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repository"
    participant PR as "Pull Request"
    participant CI as "GitHub Actions"
    participant Review as "Code Review"
    participant Master as "master Branch"
    
    Dev->>Fork: Clone & create branch
    Dev->>Fork: Implement changes
    Note over Dev,Fork: Follow existing code style<br/>No over-engineering<br/>Extensive testing
    Dev->>PR: Submit pull request
    PR->>CI: Trigger build pipeline
    Review->>PR: Review code quality
    Note over Review: Check: format, style, performance,<br/>economic features
    Review-->>Dev: Request changes or approve
    Dev->>PR: Address feedback
    PR->>Master: Merge if approved
```

**Sources:** [TODO.txt:1-176](), [TS/readme.html:241-242]()

### Code Standards

Contributors should adhere to the following principles based on the codebase philosophy:

| Principle | Description |
|-----------|-------------|
| **Format consistency** | Match existing formatting and naming conventions. |
| **Code style** | Use non-redundant style—avoid copy-pasting and needless abstractions. |
| **Feature economy** | New UI elements have cost; features for few users may not belong in master [TODO.txt:168-170](). |
| **Performance** | Performance is critical; TreeSheets aims to use minimal memory (e.g., 5MB for 100 pages) [TS/readme.html:233-236](). |

**Sources:** [TS/readme.html:233-236](), [TODO.txt:168-170]()

## Documentation Sources

### Primary Documentation

| Resource | Location | Purpose |
|----------|----------|---------|
| **TODO.txt** | Repository root | Future features, known issues, development notes [TODO.txt:1-176]() |
| **TS/readme.html** | User-facing | Download links, feature overview [TS/readme.html:1-244]() |
| **TS/docs/donations.html** | History | Sponsor information and historical project support [TS/docs/donations.html:1-68]() |

### Development Notes

The `TODO.txt` file contains unstructured development notes organized into categories, including platform-specific bug tracking and future scripting API improvements.

```mermaid
graph TD
    "TODO.txt" --> "Feature Requests"
    "TODO.txt" --> "Known Bugs"
    "TODO.txt" --> "Scripting System"
    
    "Feature Requests" --> "JSON export"
    "Feature Requests" --> "Spellchecker"
    "Feature Requests" --> "Excel style formulas"
    
    "Known Bugs" --> "OSX: IME input"
    "Known Bugs" --> "Linux: Undo log fix"
    "Known Bugs" --> "Windows: Debug messages"
    
    "Scripting System" --> "ts_goto_child error handling"
```

**Sources:** [TODO.txt:1-176](), [TODO.txt:3-3](), [TODO.txt:50-52](), [TODO.txt:55-55](), [TODO.txt:96-96](), [TODO.txt:138-138](), [TODO.txt:160-160]()

## Project Metadata

### Author and Copyright

- **Author**: Wouter van Oortmerssen [TS/readme.html:244]()
- **Copyright**: Historically supported by donations 2008-2018. The total amount donated from 2008 to 2018 was $2007 [TS/docs/donations.html:61-62]().
- **License**: Open Source [TS/readme.html:158]()

**Sources:** [TS/readme.html:244](), [TS/docs/donations.html:61-62]()

### Supported Localizations

TreeSheets supports several languages via Gettext. Localized documentation and tutorial files are provided in the distribution.
- English (default) [TS/readme.html:1]()

For detailed translation information, see [Supported Languages](#6.2) and [Translation Workflow](#6.3). For information on how to manage external file imports or export formats like JSON and XML, see [Roadmap and TODO](#10.1).

**Sources:** [TODO.txt:10-14](), [TODO.txt:77-78](), [TODO.txt:138-138]()

---

# Page: Roadmap and TODO

# Roadmap and TODO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- TODO.txt
- TS/docs/donations.html
- TS/readme.html

</details>



## Purpose and Scope

This document catalogs the planned features, enhancement ideas, bug fixes, and future development directions for TreeSheets. The content is primarily derived from `TODO.txt`, which serves as the project's living roadmap of requested features, known issues, and development priorities. It also incorporates status information from project documentation such as `readme.html` and `donations.html`.

For information about currently known bugs and workarounds, see [Known Issues](#10.2). For information about the scripting system that many TODO items reference, see [Scripting System](#7).

---

## Organization of TODO Items

The roadmap is organized into several categories reflecting different priorities and feasibility levels, ranging from active implementation to items deferred due to technical limitations.

```mermaid
graph TB
    subgraph "Active_Development"
        HighPriority["High_Priority_Items<br/>(Actively_Being_Worked_On)"]
        Features["Feature_Requests<br/>(Community_Requested)"]
        Bugs["Bug_Fixes<br/>(Platform-Specific_&_General)"]
    end
    
    subgraph "Needs_Investigation"
        SpecialTest["Requires_Special_Test<br/>(Difficult_to_Reproduce)"]
        Unreproducible["Unreproducible_Issues<br/>(Cannot_Consistently_Reproduce)"]
    end
    
    subgraph "Deferred_or_Not_Planned"
        HardToDo["Hard_to_Do_/_Not_Worth_Effort<br/>(Technical_Limitations)"]
        Untestable["Untestable<br/>(No_Test_Environment)"]
        Unfixable["Unfixable<br/>(External_Dependency_Issues)"]
    end
    
    TODO["TODO.txt"] --> HighPriority
    TODO --> Features
    TODO --> Bugs
    TODO --> SpecialTest
    TODO --> Unreproducible
    TODO --> HardToDo
    TODO --> Untestable
    TODO --> Unfixable
    
    HighPriority --> Implementation["Implementation"]
    Features --> Evaluation["Evaluation"]
    Bugs --> Testing["Testing"]
    
    SpecialTest --> Testing
    Unreproducible --> Monitoring["Monitoring"]
    
    HardToDo --> Archive["Archive"]
    Untestable --> Archive
    Unfixable --> Archive
```

**Sources:** [TODO.txt:1-171]()

---

## High-Priority Items

### Script System Improvements

Current scripting functions within the `ScriptInterface` implementation often fail silently when provided with invalid indices or parameters.

| Item | Description | Reference |
|------|-------------|----------|
| Error reporting | Update functions like `ts_goto_child` to provide errors rather than failing silently | [TODO.txt:3]() |

**Sources:** [TODO.txt:3]()

### Cell Sizing and Layout Logic

Adjustments to how the system calculates initial sizes and handles hierarchical scaling.

| Item | Description | Reference |
|------|-------------|----------|
| Size inheritance | When pasting/typing in new cell, prefer size to right or below rather than average or above | [TODO.txt:5-6]() |
| Vertical spacing | Implement a method to configure vertical spacing on fonts | [TODO.txt:8]() |
| Scaling bug | Fix size 0 cells becoming size -5 in parent while children stay at 0, causing rendering artifacts | [TODO.txt:19-20]() |
| Margin Config | Make `g_cell_margin` a configurable setting | [TODO.txt:90]() |

**Sources:** [TODO.txt:5-6](), [TODO.txt:8](), [TODO.txt:19-20](), [TODO.txt:90]()

### Undo System Reliability

The `UndoItem` and `UndoStack` management requires fixes for specific edge cases.

| Item | Description | Reference |
|------|-------------|----------|
| Script Execution | Pressing "run" can affect text size and does not support undo | [TODO.txt:22]() |
| Sequence bug | Inserting text, followed by `INS` (inserting cell), then `Ctrl-Z` undoes text incorrectly | [TODO.txt:31]() |
| Mouse interaction | `Alt+scrollwheel` actions are not currently recorded in the undo log | [TODO.txt:59]() |

**Sources:** [TODO.txt:22](), [TODO.txt:31](), [TODO.txt:59]()

---

## Feature Requests by Category

```mermaid
graph LR
    subgraph "Import/Export_Features"
        AutoImport["Auto-import/merge<br/>external_files"]
        JSON["JSON_export"]
        OPML["OPML_read/write<br/>for_iOS_editing"]
        XMLImprove["Improved_XML<br/>closer_to_native_format"]
    end
    
    subgraph "Collaboration_Features"
        Dropbox["Dropbox_text_file_sync"]
        AutoReload["Auto_reload<br/>documents"]
        FileWatch["File_system_watch<br/>polling"]
    end
    
    subgraph "Formula_System"
        ExcelFormulas["Excel-style_formulas"]
        DatabaseQuery["SQL-like_queries<br/>on_TreeSheets"]
    end
    
    subgraph "UI/UX_Improvements"
        SpellCheck["Spell_checker"]
        FoldAll["Fold/unfold_all"]
        BetterFold["Better_fold_icon"]
        WordCount["Word_count_feature"]
        Search["Improved_search<br/>(F6_enhancements)"]
    end
    
    subgraph "Advanced_Features"
        Drawing["Drawing_tool"]
        DateTime["Date/time_stamp_insertion"]
    end
    
    TODO["TODO.txt"] --> AutoImport
    TODO --> JSON
    TODO --> OPML
    TODO --> XMLImprove
    TODO --> Dropbox
    TODO --> AutoReload
    TODO --> FileWatch
    TODO --> ExcelFormulas
    TODO --> DatabaseQuery
    TODO --> SpellCheck
    TODO --> FoldAll
    TODO --> BetterFold
    TODO --> WordCount
    TODO --> Search
    TODO --> Drawing
    TODO --> DateTime
```

**Sources:** [TODO.txt:10-171]()

### Import and Export Enhancements

| Feature | Description | Reference |
|---------|-------------|-----------|
| Auto-import/merge | Dashboard mode where grid contents are replaced by external text files and auto-exported | [TODO.txt:10-14]() |
| JSON export | Provide native JSON export for web/external tool interoperability | [TODO.txt:138]() |
| OPML support | Read/write OPML for compatibility with iOS apps like Carbonfin | [TODO.txt:92]() |
| XML improvements | Align XML schema closer to the native `.cts` format for better fidelity | [TODO.txt:77]() |
| Link Previews | Hover-over or inline previews for `http` and file links (especially images) | [TODO.txt:16-17]() |
| HTML image export | Support image inclusion in HTML exports | [TODO.txt:133-134]() |

**Sources:** [TODO.txt:10-14](), [TODO.txt:16-17](), [TODO.txt:77](), [TODO.txt:92](), [TODO.txt:133-134](), [TODO.txt:138]()

### Collaboration and Synchronization

A major roadmap theme is improving the experience for users syncing via Dropbox or other file-sharing services.

```mermaid
flowchart TD
    DocumentSave["Document::Save()"]
    SystemCheck["System::CheckForChanges"]
    TextFile["External_Text_File<br/>(Indented_format)"]
    
    DocumentSave -->|"Triggers_Sync"| TextFile
    TextFile -->|"Timestamp_Check"| SystemCheck
    
    subgraph "Sync_Logic"
        Merge["Merge_Algorithm"]
        FileWatch["Polling_Mechanism"]
    end
    
    SystemCheck --> FileWatch
    FileWatch --> Merge
```

| Feature | Description | Reference |
|---------|-------------|-----------|
| File system watch | Replace broken implementation with a polling mechanism for `doc` timestamps | [TODO.txt:37-38](), [TODO.txt:124]() |
| Auto-save | Option to auto-save whenever the application window is de-focused | [TODO.txt:158]() |
| Change detection | Fix lack of change detection on macOS/Linux for shared folder workflows | [TODO.txt:37]() |

**Sources:** [TODO.txt:37-38](), [TODO.txt:124](), [TODO.txt:158]()

### UI and User Experience

| Feature | Description | Reference |
|---------|-------------|-----------|
| Spell checker | Integration of a spellchecking engine | [TODO.txt:82]() |
| Fold/unfold all | Global operation to toggle folding state across the entire document | [TODO.txt:71]() |
| Word count | Implement word counting for the whole document and the current `Cell` | [TODO.txt:44]() |
| Search (F6) | Fix F6 not finding all occurrences; add backwards search | [TODO.txt:33](), [TODO.txt:35]() |
| Cell splitting | Shortcut (e.g., `Shift+Enter`) to split a cell at the current cursor position | [TODO.txt:73]() |
| Navigation | Browser-like history for selections (Alt+Arrows) | [TODO.txt:118]() |
| Drawing Tool | Simple drawing tools within cells leveraging existing bitmap support | [TODO.txt:75]() |
| Date/Time | Insert a date stamp or time stamp into the current cell | [TODO.txt:152]() |

**Sources:** [TODO.txt:33](), [TODO.txt:35](), [TODO.txt:44](), [TODO.txt:71](), [TODO.txt:73](), [TODO.txt:75](), [TODO.txt:82](), [TODO.txt:118](), [TODO.txt:152]()

---

## Platform-Specific Issues

### macOS (OSX)

| Issue | Description | Reference |
|-------|-------------|-----------|
| Retina Rendering | Support high-DPI retina text rendering | [TODO.txt:25-26]() |
| IME Input | Fix issues where Japanese/Chinese IME events do not reach `OnChar` or `OnKeyDown` | [TODO.txt:50-51]() |

**Sources:** [TODO.txt:25-26](), [TODO.txt:50-51]()

### Linux

| Issue | Description | Reference |
|-------|-------------|-----------|
| Character loss | Typing at high speeds occasionally results in lost characters (64-bit) | [TODO.txt:98]() |
| Key Bindings | `Ctrl+I` maps to tab advancement instead of Italics | [TODO.txt:100]() |
| UI Stability | Window resizing can trigger red borders or unresponsiveness (wxWidgets issue) | [TODO.txt:102-103]() |
| Unicode | `wxIsalnum` failures for specific Unicode characters | [TODO.txt:67]() |

**Sources:** [TODO.txt:67](), [TODO.txt:98](), [TODO.txt:100](), [TODO.txt:102-103]()

### Windows

| Issue | Description | Reference |
|-------|-------------|-----------|
| Debug spam | Unnecessary debug messages in non-admin mode | [TODO.txt:55]() |

**Sources:** [TODO.txt:55]()

---

## Technical Debt and Limitations

### Deferred Items (Hard to Do)

| Item | Reason | Reference |
|------|--------|-----------|
| Printing | Alpha transparency in rounded lines often prints as black; requires vector rewrite | [TODO.txt:107-109]() |

**Sources:** [TODO.txt:107-109]()

---

## Community and Development Status

TreeSheets remains an active open-source project. Development priorities are influenced by community feedback via the Discord server and GitHub.

| Metric | Status | Reference |
|--------|--------|-----------|
| Licensing | Free & Open Source | [readme.html:237]() |
| Donations | No longer requested (Project self-sustaining) | [donations.html:61]() |
| Primary Support | Discord and Google Groups | [readme.html:239-240]() |

**Sources:** [donations.html:61](), [readme.html:237-240]()

---

# Page: Known Issues

# Known Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- TODO.txt
- TS/docs/donations.html
- TS/readme.html

</details>



This page documents currently known bugs, platform-specific issues, and technical debt for TreeSheets as identified in the project's tracking documentation. For planned features and enhancements, see [10.1 Roadmap and TODO]().

---

## Overview

The TreeSheets codebase maintains a live list of technical debt, bugs, and platform-specific quirks in `TODO.txt`. These issues range from high-level UI inconsistencies to deep-seated rendering bugs within the wxWidgets abstraction layer and the recursive data model. Key areas of concern include the selection state during tab operations, undo/redo consistency, and cross-platform input handling.

**Sources:** [TODO.txt:1-170]()

---

## Issue Distribution by System Component

The following diagram maps known issues to the specific classes and files responsible for their behavior, bridging natural language bug reports to code entities.

**Issue to Code Entity Mapping**
```mermaid
graph TB
    subgraph "UI_Layer"
        TabManagement["Tab Management<br/>(TSFrame)<br/>Line 28: Reordering disables editing<br/>Line 114: Ctrl+Shift+Tab backwards"]
        EventHandling["Event Handling<br/>(TSCanvas)<br/>Line 59: Alt+scrollwheel not undoable<br/>Line 42: Menu CTRL detection failure"]
        Selection["Selection System<br/>(Selection)<br/>Line 28: No selection after tab ops"]
    end
    
    subgraph "Rendering_and_Data"
        TextRendering["Text & Fonts<br/>(Text)<br/>Line 25: macOS Retina rendering<br/>Line 8: Vertical spacing control"]
        CellRendering["Cell Layout<br/>(Cell/Grid)<br/>Line 19: Size 0 paste rendering bug<br/>Line 57: Wrap in Parent border color"]
        PrintingIssues["Printing<br/>(Document)<br/>Line 107: Rounded line alpha on printers"]
    end
    
    subgraph "Platform_Specific"
        MacOS["macOS Issues<br/>Line 50: IME input failure<br/>Line 37: File change detection"]
        Windows["Windows Issues<br/>Line 55: Non-admin debug messages<br/>Line 131: Explorer .cts association error"]
        Linux["Linux Issues<br/>Line 98: Character loss on fast typing<br/>Line 100: Ctrl+I tab conflict<br/>Line 102: Window resize hangs"]
    end
    
    subgraph "Core_Logic"
        UndoRedo["Undo/Redo<br/>Line 22: Run affects size, no undo<br/>Line 31: INS+Ctrl-Z text undo bug"]
        Search["Search<br/>Line 33: F6 find next misses occurrences"]
        Scripting["Scripting Interface<br/>(TreeSheetsScriptImpl)<br/>Line 3: Silent failure on bad indices"]
    end

    TabManagement --> TSFrame["TSFrame"]
    EventHandling --> TSCanvas["TSCanvas"]
    TextRendering --> Text["Text"]
    CellRendering --> Cell["Cell"]
    UndoRedo --> Document["Document"]
    Scripting --> TreeSheetsScriptImpl["TreeSheetsScriptImpl"]
```

**Sources:** [TODO.txt:1-170](), [TS/readme.html:218-232]()

---

## Critical Bugs

### Tab and Selection State
**Line 28-29**: Reordering tabs via the `wxAuiNotebook` interface in `TSFrame` can occasionally disable the editing state, leaving the user with no active selection. Similarly, closing a sheet may leave remaining sheets in an uneditable state where no `Selection` object is properly initialized or focused.

**Affected Components**: `TSFrame` and `TSCanvas`.

### Undo/Redo Inconsistencies
The `UndoStack` managed by the `Document` class does not capture all state mutations:

| Issue | Description | File Context | Line |
|-------|-------------|--------------|------|
| **Run Operation** | The "Run" command (formula evaluation) can modify text sizes globally but fails to record these changes in the `UndoStack`. | `Document` | [TODO.txt:22-23]() |
| **Atomic Undo** | Inserting text followed by a cell insertion (`INS`) and then `Ctrl-Z` undoes both the structural change and the preceding text entry, rather than just the last action. | `Document` | [TODO.txt:31]() |
| **Zoom Undo** | `Alt + Scrollwheel` zoom level changes are not recorded as undoable actions. | `TSCanvas` | [TODO.txt:59]() |

**Sources:** [TODO.txt:22-59]()

---

## Platform-Specific Issues

### macOS (OSX)
*   **Retina Rendering (Line 25)**: Text rendering does not currently utilize high-DPI Retina capabilities, leading to sub-optimal clarity on modern Apple displays.
*   **IME Input (Line 50-51)**: Input Method Editors for languages like Japanese do not trigger `OnChar` or `OnKeyDown` events in `TSCanvas`, making multi-stroke character entry impossible.
*   **File Monitoring (Line 37)**: Lack of reliable file change detection when using cloud services like DropBox; requires transition to `wxFileSystemWatcher` or polling of document filestamps.

### Linux
*   **Keystroke Dropping (Line 98, 126)**: Reports of character loss when typing at high speeds on 64-bit systems, or every second keystroke failing to arrive at the `TSCanvas` view.
*   **Shortcut Conflicts (Line 100)**: `Ctrl+I` is intercepted as a "Next Tab" command by some window managers/GTK settings instead of triggering Italics in `Text`.
*   **GTK/wxWidgets Hang (Line 102-103)**: Resizing the window can lead to a "red blinking border" and application unresponsiveness, linked to upstream `wxWidgets` ticket #14871.

### Windows
*   **Shell Integration (Line 131)**: Opening `.cts` files directly from Windows Explorer can trigger a "connection error" on fresh installations.
*   **Permissions (Line 55)**: Unnecessary debug output generated when running in non-administrator mode.

**Sources:** [TODO.txt:25-131]()

---

## Functional Limitations and Workarounds

### Rendering and Layout
*   **Size 0 Inheritance (Line 19-20)**: Pasting a cell with font size 0 into a parent with a negative size (e.g., -5) causes children to maintain size 0, resulting in disproportionate rendering as the children do not inherit the parent's relative sizing.
*   **Border Colors (Line 57)**: The "Wrap in Parent" operation does not consistently respect or inherit border colors from the selection.
*   **Printing Alpha (Line 107-108)**: Rounded corners use bitmaps that may render with black alpha channels on certain printer drivers.
    *   *Workaround*: Draw using actual line primitives when in printing mode.
*   **Image Loading (Line 79-80)**: Some PNGs fail to load; a transition to `sbimage` for more robust loading is suggested.
*   **Folding and Images (Line 140, 150)**: Folding a cell currently causes embedded images to disappear or be replaced by a plus symbol. Images should be retained or visually indicated during folding.

### Scripting Engine
**Line 3**: Native functions in the Lobster integration (e.g., `ts_goto_child`) fail silently if passed an out-of-bounds index.

**Code-to-System Logic Flow**
```mermaid
graph LR
    subgraph "Script_Execution_Flow"
        LobsterVM["Lobster VM"] -- "Calls Native" --> ScriptImpl["TreeSheetsScriptImpl"]
        ScriptImpl -- "Index Access" --> Grid["Grid/Cell Data"]
        Grid -- "Invalid Index" --> Error["Silent Failure<br/>(Current Issue)"]
    end

    subgraph "Proposed_Fix"
        BoundsCheck["Add Bounds Check"] -- "Throws" --> VMError["VM Error Exception"]
    end

    Error -.-> BoundsCheck
```

**Sources:** [TODO.txt:3-150]()

---

## Internationalization and Encoding
*   **Word Breaking (Line 67-69)**: `wxIsalnum` fails for certain Unicode characters, causing the layout engine in `Text::RelLayout` to break words in the middle of international strings.
*   **Locale Conflicts (Line 68)**: Specific system locale settings interfere with the word-splitting logic, requiring a move toward `ispunct` based splits to ensure consistent behavior across regions.

**Sources:** [TODO.txt:67-69]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- README.md
- TS/docs/script_reference.html
- TS/docs/tutorial-pt_BR.html
- TS/examples/tutorial-pt_BR.cts
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot
- platform/osx/Info.plist
- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/lobster_impl.cpp
- src/main.cpp
- src/script_interface.h
- src/selection.h
- src/system.h
- src/text.h
- src/treesheets_impl.h
- src/tsapp.h
- src/tscanvas.h
- src/tsframe.h
- src/wxtools.h

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the TreeSheets project. It serves as a technical reference for engineers to map conceptual logic to specific code entities.

## 1. Core Data Structures

The fundamental hierarchy of a TreeSheets document is composed of recursive `Cell` and `Grid` objects.

### Cell
The `Cell` is the primary unit of data. It can contain text, an image, and/or a nested `Grid`.
*   **Implementation**: Defined in `src/cell.h` [src/cell.h:22]().
*   **Key Members**:
    *   `text`: A `Text` object holding the cell's string content and styling [src/cell.h:34]().
    *   `grid`: A pointer to a child `Grid` object, or `nullptr` if the cell is a leaf [src/cell.h:35]().
    *   `celltype`: Defines the evaluation behavior (e.g., `CT_DATA`, `CT_CODE`, `CT_VARD`) [src/cell.h:33]().
*   **Methods**:
    *   `Layout()`: Calculates the size required to render the cell and its contents [src/cell.h:88-133]().
    *   `Render()`: Draws the cell, its background, and its header onto the device context [src/cell.h:135-182]().

### Grid
A `Grid` is a 2D array of `Cell` pointers.
*   **Implementation**: Defined in `src/grid.h` [src/grid.h:1]().
*   **Key Members**:
    *   `cells`: A vector of `unique_ptr<Cell>` representing the 2D grid in row-major order [src/grid.h:5]().
    *   `xs`, `ys`: The horizontal and vertical dimensions of the grid [src/grid.h:9-10]().
    *   `colwidths`: A vector storing the calculated width for each column [src/grid.h:7]().
*   **Methods**:
    *   `C(x, y)`: A helper function to access a cell at specific coordinates [src/grid.h:20-28]().
    *   `Layout()`: Handles recursive size calculation for the grid and its children [src/grid.h:118-162]().

### Selection
Represents the user's current focus, which can range from a single cursor position in text to a sub-rectangle of cells across a grid.
*   **Implementation**: Defined in `src/selection.h` [src/selection.h:1-11]().
*   **Logic**: A selection tracks the target `Grid`, the coordinates `x, y`, and the dimensions `xs, ys`. It also tracks text cursor positions (`cursor`, `cursorend`) for fine-grained editing [src/selection.h:13-14]().

**Data Model Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document"]
        Table["Grid/Table"]
        Item["Cell/Item"]
    end

    subgraph "Code Entity Space"
        Document["struct Document"]
        Grid["struct Grid"]
        Cell["struct Cell"]
        Text["struct Text"]
    end

    Doc --> Document
    Table --> Grid
    Item --> Cell

    Document -- "root" --> Cell
    Cell -- "grid" --> Grid
    Grid -- "cells" --> Cell
    Cell -- "text" --> Text
```
Sources: [src/cell.h:22-43](), [src/grid.h:1-18](), [src/document.h:11-35](), [src/text.h:1-9](), [src/selection.h:1-14]()

---

## 2. System and Lifecycle

### System
A global singleton that manages application-wide state, configuration, and shared resources like the image list and the formula evaluator.
*   **Implementation**: `struct System` in `src/system.h` [src/system.h:1]().
*   **Responsibilities**:
    *   `cfg`: Interface for `wxConfigBase` to persist user preferences [src/system.h:13]().
    *   `imagelist`: Global repository of all `Image` objects used across all open documents to ensure deduplication via hashing [src/system.h:18]().
    *   `evaluator`: The engine responsible for processing formula cells [src/system.h:15]().

### TSFrame
The main window of the application, inheriting from `wxFrame`. It manages the `wxAuiNotebook` (tabs) and the menu system.
*   **Implementation**: Referenced as `sys->frame` [src/system.h:2]().
*   **Key Functions**:
    *   `NewTabDoc()`: Creates a new document and associated canvas [src/system.h:118-122]().

### TSCanvas
The drawing surface where a `Document` is rendered. It handles mouse and keyboard events and translates them into document actions.
*   **Implementation**: Referenced as a member in `Document` [src/document.h:12]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "UI Layer"
        TSFrame["TSFrame (Main Window)"]
        TSCanvas["TSCanvas (Drawing Area)"]
    end

    subgraph "Logic Layer"
        System["System (Global State)"]
        Document["Document (Active File)"]
    end

    TSFrame -- "contains" --> TSCanvas
    TSCanvas -- "references" --> Document
    Document -- "uses" --> System
    System -- "manages" --> TSFrame
```
Sources: [src/system.h:1-65](), [src/document.h:11-35](), [src/system.h:118-122]()

---

## 3. Specialized Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TSFF** | "TreeSheets File Format". The 4-byte magic header for `.cts` files. | [src/document.h:168]() |
| **RelSize** | "Relative Size". An integer representing font size relative to the default. | [src/text.h:5](), [src/text.h:88-91]() |
| **Tiny** | A rendering state where a cell is too small to display text, rendered as a line or line segment. | [src/cell.h:39](), [src/grid.h:118-122]() |
| **StyleBits** | A bitmask representing text formatting (Bold=1, Italic=2, Fixed=4, Underline=8, Strikethrough=16). | [src/main.cpp:268-273]() |
| **Folded** | A state where a Grid is hidden, and its parent cell displays a "fold" icon. | [src/grid.h:18](), [src/text.h:16]() |
| **Evaluation Type** | The role of a cell in the calculation engine (Data, Code, Variable Assign, etc.). | [src/cell.h:9]() |
| **DS_...** | "Draw Style". Enum for cell visual representation (DS_GRID, DS_BLOBSHIER, DS_BLOBLINE). | [src/cell.h:14]() |
| **TS_VERSION** | The current internal file format version number (currently 25). | [src/main.cpp:3](), [src/document.h:169]() |

Sources: [src/main.cpp:3](), [src/main.cpp:268-273](), [src/cell.h:9-14](), [src/text.h:5-16](), [src/grid.h:18](), [src/document.h:168-169]()

---

## 4. Scripting and Automation

### Lobster Integration
TreeSheets embeds the Lobster programming language to allow users to programmatically manipulate documents.
*   **ScriptInterface**: An abstract interface defining the operations a script can perform on the codebase [src/script_interface.h]().
*   **TreeSheetsScriptImpl**: The concrete implementation of `ScriptInterface` that maps Lobster calls to internal `Document` and `Cell` mutations [src/treesheets_impl.h:1-210]().

**Scripting Data Flow**
```mermaid
graph TD
    subgraph "Lobster VM Space"
        LScript["User Script (.lobster)"]
        LBuiltins["Native Functions (lobster_impl.cpp)"]
    end

    subgraph "Bridge Entity"
        TSImpl["struct TreeSheetsScriptImpl"]
    end

    subgraph "Core Entity Space"
        Doc["struct Document"]
        CurrentCell["Cell* current"]
    end

    LScript --> LBuiltins
    LBuiltins -- "calls si->" --> TSImpl
    TSImpl -- "mutates" --> Doc
    TSImpl -- "navigates" --> CurrentCell
```
Sources: [src/treesheets_impl.h:1-12](), [src/treesheets_impl.h:107-123](), [src/lobster_impl.cpp:13-197]()

---

## 5. Build and Distribution Terms

*   **A_... Enums**: Action IDs used for menu items and command dispatching (e.g., `A_SAVEALL`, `A_ZOOMIN`). [src/main.cpp:41-265]().
*   **Zlib Compression**: The method used to compress the `Grid` data within the `.cts` binary format. [src/document.h:188]().
*   **Portable Mode**: A state where configuration is read from `TreeSheets.ini` in the working directory rather than system-wide config. [src/system.h:65-67]().
*   **Gettext / .pot**: The system used for internationalization. The `.pot` template file contains all translatable strings. [TS/translations/ts.pot:1-19]()
*   **Stdafx.h**: The precompiled header containing core dependencies (wxWidgets, STL). [src/stdafx.h:1-90]().
*   **CI/CD Build Matrix**: Automated builds for Windows (x64/ARM64), Linux (x64/ARM64), and macOS Universal via GitHub Actions. [.github/workflows/build.yml:12-169]().
*   **FetchContent**: The CMake mechanism used to pull and build dependencies like `wxWidgets 3.3.3` and `Lobster v2026.4`. [CMakeLists.txt:71-86]().

Sources: [src/main.cpp:41-265](), [src/document.h:188](), [src/system.h:65-67](), [TS/translations/ts.pot:1-19](), [src/stdafx.h:1-90](), [.github/workflows/build.yml:12-169](), [CMakeLists.txt:71-86]()