<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 1 Cutter Overview · fetched 2026-11-16 -->

# Cutter Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/apidoc.py](docs/apidoc.py)

</details>



Cutter is a free and open-source reverse engineering platform powered by rizin. It provides a modern, user-friendly interface for binary analysis while leveraging rizin's powerful analysis capabilities. This document provides a high-level overview of Cutter's purpose, architecture, and key components.

For detailed information about building and installing Cutter, see [Building and Installation](#1.1). For codebase organization information, see [Project Structure](#1.2).

## Purpose and Key Features

Cutter aims to be an advanced and customizable reverse engineering platform while maintaining a focus on user experience. Created by reverse engineers for reverse engineers, it provides an integrated environment for binary analysis with features including:

- Disassembly view with syntax highlighting
- Graph view for function flow visualization
- Hexdump view for raw binary data
- Decompiler integration
- Binary information analysis (strings, imports, exports, etc.)
- Debugging capabilities
- Python and native plugin support
- Jupyter notebook integration

Sources: [README.md:3-5](), [README.md:48-53]()

## High-Level Architecture

Cutter is structured around a core that interfaces with rizin, surrounded by various specialized widgets that provide different analysis and visualization capabilities.

```mermaid
graph TD
    subgraph "Core Components"
        CutterCore["CutterCore<br><i>Bridge to rizin</i>"]
        CutterApp["CutterApplication<br><i>Main application</i>"]
        MainWindow["MainWindow<br><i>Primary UI container</i>"]
        Config["Configuration<br><i>Settings management</i>"]
    end

    subgraph "Analysis Engine"
        Rizin["rizin<br><i>RE framework</i>"]
        CutterCore -->|uses| Rizin
    end

    subgraph "User Interface"
        MemoryViews["Memory Views<br><i>DisassemblyWidget<br>HexdumpWidget<br>GraphWidget</i>"]
        AnalysisViews["Analysis Views<br><i>FunctionsWidget<br>StringsWidget<br>SectionsWidget</i>"]
        DebuggingViews["Debugging Views<br><i>DebugActions<br>RegistersWidget</i>"]
        Dashboard["Dashboard<br><i>Binary overview</i>"]
        Console["ConsoleWidget<br><i>Command interface</i>"]
    end

    CutterApp -->|creates| MainWindow
    CutterApp -->|initializes| CutterCore
    CutterApp -->|manages| Config
    
    MainWindow -->|contains| MemoryViews
    MainWindow -->|contains| AnalysisViews
    MainWindow -->|contains| DebuggingViews
    MainWindow -->|contains| Dashboard
    MainWindow -->|contains| Console
    
    MemoryViews -->|queries| CutterCore
    AnalysisViews -->|queries| CutterCore
    DebuggingViews -->|queries| CutterCore
    Dashboard -->|queries| CutterCore
    Console -->|executes commands in| CutterCore
```

Sources: [README.md:5](), [.gitmodules:1-3]()

## Core Components

### CutterCore

The `CutterCore` class serves as the bridge between Cutter's user interface and the rizin engine. It handles:
- Loading and analysis of binary files
- Command execution and result retrieval
- Memory navigation and seeking
- Management of analysis data (functions, strings, sections, etc.)

For more details about this critical component, see [CutterCore Class](#2.1).

### CutterApplication

The `CutterApplication` class is the entry point of the application, responsible for:
- Initializing the application environment
- Creating the main window
- Managing application-wide settings and configurations
- Handling command-line arguments
- Coordinating the application lifecycle

For more information about the application startup and shutdown process, see [Application Lifecycle](#2.2).

### MainWindow

The `MainWindow` class is the primary UI container that:
- Manages the layout and organization of widgets
- Handles user interface actions and events
- Provides the main toolbar and menus
- Coordinates interaction between different widgets

## Widget Hierarchy and Data Flow

Cutter's user interface is composed of dockable widgets that inherit from base classes providing common functionality.

```mermaid
graph TD
    subgraph "Base Widget Classes"
        CDW["CutterDockWidget<br><i>Base dockable widget</i>"]
        MDW["MemoryDockWidget<br><i>Memory viewers</i>"]
        LDW["ListDockWidget<br><i>List-based widgets</i>"]
        AIM["AddressableItemModel<br><i>Model with address access</i>"]
    end

    subgraph "Memory Visualization"
        DisasmWidget["DisassemblyWidget<br><i>Assembly code view</i>"]
        HexWidget["HexdumpWidget<br><i>Raw memory view</i>"]
        GraphWidget["GraphWidget<br><i>Control flow graph</i>"]
        DecompWidget["DecompilerWidget<br><i>Decompiled code</i>"]
    end

    subgraph "Analysis Widgets"
        FuncWidget["FunctionsWidget<br><i>Function listing</i>"]
        StringsWidget["StringsWidget<br><i>Strings listing</i>"]
        SectionsWidget["SectionsWidget<br><i>Sections listing</i>"]
        ImportsWidget["ImportsWidget<br><i>Imports listing</i>"]
    end

    CDW --> MDW
    CDW --> LDW
    
    MDW --> DisasmWidget
    MDW --> HexWidget
    MDW --> GraphWidget
    MDW --> DecompWidget
    
    LDW --> FuncWidget
    LDW --> StringsWidget
    LDW --> SectionsWidget
    LDW --> ImportsWidget
    
    AIM --> FuncModel["FunctionModel"]
    AIM --> StringsModel["StringsModel"]
    AIM --> SectionsModel["SectionsModel"]

    DisasmWidget -->|seekable| HexWidget
    DisasmWidget -->|seekable| GraphWidget
    DisasmWidget -->|seekable| DecompWidget
    
    FuncWidget -->|seek to function| DisasmWidget
```

Sources: Based on diagram provided in system information

## Command and Analysis Data Flow

User interactions in Cutter trigger a flow of commands and data between the UI and rizin engine:

```mermaid
flowchart TD
    subgraph "User Actions"
        UI["User Interface"]
        Command["Command Entry"]
        Navigation["Navigation/Seek"]
    end

    subgraph "Core Execution"
        CutterCore["CutterCore"]
        AsyncTask["AsyncTaskManager"]
        CommandTask["CommandTask"]
        AnalysisTask["AnalysisTask"]
        RizinCore["RzCore"]
    end

    subgraph "Data Models"
        Functions["Function List"]
        Strings["Strings List"]
        Sections["Sections Data"]
        Disassembly["Disassembly Data"]
        Graph["Graph Data"]
    end

    UI --> Command
    UI --> Navigation
    
    Command --> CutterCore
    Navigation --> CutterCore
    
    CutterCore --> AsyncTask
    AsyncTask --> CommandTask
    AsyncTask --> AnalysisTask
    
    CommandTask --> RizinCore
    AnalysisTask --> RizinCore
    
    RizinCore --> Functions
    RizinCore --> Strings
    RizinCore --> Sections
    RizinCore --> Disassembly
    RizinCore --> Graph
    
    Functions --> UI
    Strings --> UI
    Sections --> UI
    Disassembly --> UI
    Graph --> UI
```

Sources: Based on diagram provided in system information

## File Analysis Workflow

When a user opens a binary file in Cutter, it undergoes the following process:

```mermaid
sequenceDiagram
    actor User
    participant Dialog as NewFileDialog
    participant App as CutterApplication
    participant Options as InitialOptionsDialog
    participant Core as CutterCore
    participant Analysis as AnalysisTask
    participant rizin as Rizin Core

    User->>App: Launch Cutter
    App->>Dialog: Show file open dialog
    User->>Dialog: Select file to open
    Dialog->>Options: Show analysis options
    User->>Options: Configure analysis settings
    Options->>Core: Open file with options
    Core->>rizin: Load binary
    Core->>Analysis: Create analysis task
    Analysis->>rizin: Perform analysis
    Analysis-->>Core: Analysis complete
    Core-->>App: Update UI with analysis results
    App-->>User: Display analyzed binary
```

Sources: Based on diagram provided in system information

## Extension Capabilities

Cutter provides multiple ways to extend its functionality:

### Plugin System

Cutter supports two types of plugins:
- Native C++ plugins: Deep integration with the Cutter codebase
- Python plugins: Script-based extensions using Python API

The plugin system allows for custom UI components, additional analysis capabilities, and integration with external tools.

For more details about developing plugins for Cutter, see [Advanced Features](#5) and [Python and Jupyter Integration](#5.2).

Sources: [README.md:48-54]()

### Decompiler Integration

Cutter integrates with decompilers like Ghidra's decompiler to provide C-like code representations of binary functions. This integration enhances the reverse engineering workflow by providing higher-level representations of the code alongside assembly.

For more information about decompiler capabilities, see [Decompilation](#5.1).

Sources: [README.md:50]()

## Community and Support

Cutter is developed by an active community of reverse engineers. Users can get support and contribute to the project through various channels:

- Telegram: https://t.me/cutter_re
- Mattermost: https://im.rizin.re
- IRC: #cutter on libera.chat
- Twitter: @cutter_re

For contributing to Cutter, refer to the contribution guidelines in the project documentation.

Sources: [README.md:56-63]()

---

