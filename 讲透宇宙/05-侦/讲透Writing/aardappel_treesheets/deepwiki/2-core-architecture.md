<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 2 Core Architecture · fetched 2026-11-12 -->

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

