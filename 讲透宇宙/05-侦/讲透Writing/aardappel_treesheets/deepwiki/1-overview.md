<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 1 Overview · fetched 2026-11-12 -->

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

